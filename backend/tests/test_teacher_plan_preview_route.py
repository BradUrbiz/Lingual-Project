import contextlib
import os
import unittest
from unittest import mock

from flask import Flask, session

from backend.route_deps import RouteDeps
from backend.routes.curriculum_admin import create_curriculum_admin_blueprint


def _passthrough(func):
    return func


class _Db:
    pass


def _deps():
    return RouteDeps(
        db=_Db(), firebase_auth=None,
        get_current_user_uid=lambda: (session.get('user') or {}).get('uid'),
        get_openai_client=lambda: None, get_assessment=lambda: {},
        compute_results=lambda *a, **k: {}, get_proficiency_description=lambda *a, **k: {},
        login_required=_passthrough, get_user_proficiency_context=lambda **_: '',
        build_system_prompt=lambda _c: '', get_school_request_context=lambda: None,
        set_active_school_membership=lambda *a, **k: None,
        allowed_learning_locales={'es-ES'}, allowed_minigame_types=set(),
        supported_ui_languages={'en'}, audit_logger=None,
    )


def _app():
    app = Flask(__name__)
    app.secret_key = 'test'
    app.register_blueprint(create_curriculum_admin_blueprint(_deps()))
    return app


def _login(client, uid='teacher-1'):
    with client.session_transaction() as s:
        s['user'] = {'uid': uid}


_ENGINE_PREVIEW = {
    'engineEnabled': True, 'rawTutorMode': False, 'taskType': 'information_gap',
    'correctionPosture': {'mode': 'balanced', 'recastDefault': True, 'elicitationRepeatThreshold': 2},
    'targets': [{'surface': 'la cuenta', 'kind': 'expression', 'feedbackRoute': 'recast'}],
}


class TeacherPlanPreviewRouteTests(unittest.TestCase):
    def test_flag_off_returns_disabled_without_resolving(self):
        resolver = mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user')
        m = resolver.start()
        self.addCleanup(resolver.stop)
        client = _app().test_client()
        _login(client)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('PEDAGOGY_ENGINE_TEACHER_PREVIEW', None)
            resp = client.get('/api/teacher/assignments/a1/plan-preview')
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertFalse(body['teacherPreviewEnabled'])
        self.assertIsNone(body['planPreview'])
        m.assert_not_called()  # flag-off does NOT resolve a bootstrap

    def test_flag_on_returns_engine_preview(self):
        with mock.patch.dict(os.environ, {'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1'}), \
             mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access'), \
             mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user', return_value={'mapping': {}}), \
             mock.patch('backend.routes.curriculum_admin.compile_prompt_plan', return_value=object()), \
             mock.patch('backend.routes.curriculum_admin.serialize_plan_preview', return_value=_ENGINE_PREVIEW):
            client = _app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview')
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body['teacherPreviewEnabled'])
        self.assertEqual(body['planPreview'], _ENGINE_PREVIEW)

    def test_fail_soft_on_resolver_error(self):
        with mock.patch.dict(os.environ, {'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1'}), \
             mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access'), \
             mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user', side_effect=RuntimeError('boom')):
            client = _app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview')
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json()
        self.assertTrue(body['teacherPreviewEnabled'])
        self.assertIsNone(body['planPreview'])  # fail-soft, no 500

    def test_non_teacher_403(self):
        from backend.routes.curriculum_admin import SchoolContextPermissionError
        with mock.patch.dict(os.environ, {'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1'}), \
             mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access',
                        side_effect=SchoolContextPermissionError('no')):
            client = _app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview')
        self.assertEqual(resp.status_code, 403)


class AlignmentViewRouteTests(unittest.TestCase):
    """Route-level tests for the ?realized=1 alignment overlay (flag gate + param gate)."""

    def _app_with_sessions(self, sessions):
        """Like _app() but the Db stub has list_assignment_practice_sessions."""
        class _DbWithSessions(_Db):
            def list_assignment_practice_sessions(self, _assignment_id):
                return sessions

        app = Flask(__name__)
        app.secret_key = 'test'
        app.register_blueprint(create_curriculum_admin_blueprint(RouteDeps(
            db=_DbWithSessions(), firebase_auth=None,
            get_current_user_uid=lambda: (session.get('user') or {}).get('uid'),
            get_openai_client=lambda: None, get_assessment=lambda: {},
            compute_results=lambda *a, **k: {}, get_proficiency_description=lambda *a, **k: {},
            login_required=_passthrough, get_user_proficiency_context=lambda **_: '',
            build_system_prompt=lambda _c: '', get_school_request_context=lambda: None,
            set_active_school_membership=lambda *a, **k: None,
            allowed_learning_locales={'es-ES'}, allowed_minigame_types=set(),
            supported_ui_languages={'en'}, audit_logger=None,
        )))
        return app

    def test_flag_on_realized_param_attaches_realized_block(self):
        """Flag ON + ?realized=1 + sessions → planPreview.realized present with expected keys."""
        preview_with_targets = {
            'engineEnabled': True, 'rawTutorMode': False, 'taskType': 'information_gap',
            'correctionPosture': {'mode': 'balanced', 'recastDefault': True, 'elicitationRepeatThreshold': 2},
            'targets': [
                {'surface': 'la cuenta', 'kind': 'expression', 'feedbackRoute': 'recast_first'},
            ],
        }
        sessions = [
            {'student_uid': 's1', 'session_summary': {'target_expression_hits': {'la cuenta': 3}}},
        ]
        with mock.patch.dict(os.environ, {
                'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1'}), \
             mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access'), \
             mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user', return_value={}), \
             mock.patch('backend.routes.curriculum_admin.compile_prompt_plan', return_value=object()), \
             mock.patch('backend.routes.curriculum_admin.serialize_plan_preview', return_value=preview_with_targets):
            client = self._app_with_sessions(sessions).test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        plan = resp.get_json()['planPreview']
        self.assertIn('realized', plan)
        realized = plan['realized']
        for key in ('studentCount', 'perTarget', 'neverElicited', 'alignmentRate'):
            self.assertIn(key, realized)
        self.assertEqual(realized['studentCount'], 1)

    def test_alignment_flag_off_no_realized_key(self):
        """Flag OFF + ?realized=1 → planPreview has no realized key (flag gate)."""
        with mock.patch.dict(os.environ, {
                'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': ''}), \
             mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access'), \
             mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user', return_value={}), \
             mock.patch('backend.routes.curriculum_admin.compile_prompt_plan', return_value=object()), \
             mock.patch('backend.routes.curriculum_admin.serialize_plan_preview', return_value=dict(_ENGINE_PREVIEW)):
            client = _app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn('realized', resp.get_json()['planPreview'])

    def test_no_realized_param_no_realized_key(self):
        """Flag ON but no ?realized=1 → planPreview has no realized key (param gate)."""
        with mock.patch.dict(os.environ, {
                'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1'}), \
             mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access'), \
             mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user', return_value={}), \
             mock.patch('backend.routes.curriculum_admin.compile_prompt_plan', return_value=object()), \
             mock.patch('backend.routes.curriculum_admin.serialize_plan_preview', return_value=dict(_ENGINE_PREVIEW)):
            client = _app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview')
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn('realized', resp.get_json()['planPreview'])

    def _app_with_session_fetch_error(self):
        """Like _app_with_sessions but list_assignment_practice_sessions raises."""
        class _DbWithError(_Db):
            def list_assignment_practice_sessions(self, _assignment_id):
                raise RuntimeError('db exploded')

        app = Flask(__name__)
        app.secret_key = 'test'
        app.register_blueprint(create_curriculum_admin_blueprint(RouteDeps(
            db=_DbWithError(), firebase_auth=None,
            get_current_user_uid=lambda: (session.get('user') or {}).get('uid'),
            get_openai_client=lambda: None, get_assessment=lambda: {},
            compute_results=lambda *a, **k: {}, get_proficiency_description=lambda *a, **k: {},
            login_required=_passthrough, get_user_proficiency_context=lambda **_: '',
            build_system_prompt=lambda _c: '', get_school_request_context=lambda: None,
            set_active_school_membership=lambda *a, **k: None,
            allowed_learning_locales={'es-ES'}, allowed_minigame_types=set(),
            supported_ui_languages={'en'}, audit_logger=None,
        )))
        return app

    _PREVIEW_WITH_TARGETS = {
        'engineEnabled': True, 'rawTutorMode': False, 'taskType': 'information_gap',
        'correctionPosture': {'mode': 'balanced', 'recastDefault': True, 'elicitationRepeatThreshold': 2},
        'targets': [{'surface': 'la cuenta', 'kind': 'expression', 'feedbackRoute': 'recast_first'}],
    }

    def test_no_sessions_no_realized_key(self):
        """Flag ON + ?realized=1 + no sessions → planPreview has no realized key (no-sessions guard)."""
        with mock.patch.dict(os.environ, {
                'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1'}), \
             mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access'), \
             mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user', return_value={}), \
             mock.patch('backend.routes.curriculum_admin.compile_prompt_plan', return_value=object()), \
             mock.patch('backend.routes.curriculum_admin.serialize_plan_preview',
                        return_value=dict(self._PREVIEW_WITH_TARGETS)):
            client = self._app_with_sessions([]).test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        planPreview = resp.get_json()['planPreview']
        self.assertNotIn('realized', planPreview)

    def test_sessions_fetch_error_realized_none(self):
        """Flag ON + ?realized=1 + sessions fetch raises → 200 fail-soft, realized is None."""
        with mock.patch.dict(os.environ, {
                'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1'}), \
             mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access'), \
             mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user', return_value={}), \
             mock.patch('backend.routes.curriculum_admin.compile_prompt_plan', return_value=object()), \
             mock.patch('backend.routes.curriculum_admin.serialize_plan_preview',
                        return_value=dict(self._PREVIEW_WITH_TARGETS)):
            client = self._app_with_session_fetch_error().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        planPreview = resp.get_json()['planPreview']
        self.assertIsNone(planPreview['realized'])


class UptakeTraceRouteTests(unittest.TestCase):
    """Route-level tests for realized.uptake (flag gate + fail-soft)."""

    _PREVIEW = {
        'engineEnabled': True, 'rawTutorMode': False, 'taskType': 'opinion_gap',
        'correctionPosture': {'mode': 'balanced', 'recastDefault': True, 'elicitationRepeatThreshold': 2},
        'targets': [{'surface': 'la cuenta', 'kind': 'expression', 'feedbackRoute': 'recast_first'}],
    }
    _SESSIONS = [{'student_uid': 's1', 'session_summary': {'target_expression_hits': {'la cuenta': 1}}}]
    _EVENTS = [
        {'session_id': 'sess1', 'event_type': 'feedback.elicitation', 'turn_index': 1, 'payload': {}},
        {'session_id': 'sess1', 'event_type': 'metric.target_expression_hit', 'turn_index': 2,
         'payload': {'expression': 'la cuenta', 'count': 1}},
    ]

    def _app(self, *, events=None, events_raise=False):
        captured = self._EVENTS if events is None else events

        class _Db:
            def list_assignment_practice_sessions(self, _aid):
                return UptakeTraceRouteTests._SESSIONS

            def list_assignment_learning_events(self, _aid, event_types=None):
                if events_raise:
                    raise RuntimeError('events boom')
                return captured

        app = Flask(__name__)
        app.secret_key = 'test'
        app.register_blueprint(create_curriculum_admin_blueprint(RouteDeps(
            db=_Db(), firebase_auth=None,
            get_current_user_uid=lambda: (session.get('user') or {}).get('uid'),
            get_openai_client=lambda: None, get_assessment=lambda: {},
            compute_results=lambda *a, **k: {}, get_proficiency_description=lambda *a, **k: {},
            login_required=_passthrough, get_user_proficiency_context=lambda **_: '',
            build_system_prompt=lambda _c: '', get_school_request_context=lambda: None,
            set_active_school_membership=lambda *a, **k: None,
            allowed_learning_locales={'es-ES'}, allowed_minigame_types=set(),
            supported_ui_languages={'en'}, audit_logger=None,
        )))
        return app

    def _patches(self, env):
        return [
            mock.patch.dict(os.environ, env),
            mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access'),
            mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user', return_value={}),
            mock.patch('backend.routes.curriculum_admin.compile_prompt_plan', return_value=object()),
            mock.patch('backend.routes.curriculum_admin.serialize_plan_preview',
                       return_value=dict(self._PREVIEW)),
        ]

    def test_flag_on_attaches_uptake(self):
        with contextlib.ExitStack() as stack:
            for p in self._patches({
                    'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                    'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1',
                    'PEDAGOGY_ENGINE_UPTAKE_TRACE': '1'}):
                stack.enter_context(p)
            client = self._app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        uptake = resp.get_json()['planPreview']['realized']['uptake']
        self.assertEqual(uptake['totals']['afterPrompt'], 1)
        self.assertEqual(uptake['totals']['measured'], 1)

    def test_uptake_flag_off_no_uptake_key(self):
        with contextlib.ExitStack() as stack:
            for p in self._patches({
                    'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                    'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1',
                    'PEDAGOGY_ENGINE_UPTAKE_TRACE': ''}):
                stack.enter_context(p)
            client = self._app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        realized = resp.get_json()['planPreview']['realized']
        self.assertNotIn('uptake', realized)  # flag-off: realized still present, no uptake key

    def test_uptake_fail_soft_does_not_null_realized(self):
        # events read raises -> uptake None, realized block preserved, no 500.
        with contextlib.ExitStack() as stack:
            for p in self._patches({
                    'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                    'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1',
                    'PEDAGOGY_ENGINE_UPTAKE_TRACE': '1'}):
                stack.enter_context(p)
            client = self._app(events_raise=True).test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        realized = resp.get_json()['planPreview']['realized']
        self.assertIsNotNone(realized)               # realized survives
        self.assertIn('perTarget', realized)         # realized join intact
        self.assertIsNone(realized['uptake'])        # uptake degraded to None


class VoiceFidelityFlagTestCase(unittest.TestCase):
    def test_default_off(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            from backend.services.pedagogy.integration import voice_fidelity_enabled
            self.assertFalse(voice_fidelity_enabled())

    def test_on_when_truthy(self):
        with mock.patch.dict(os.environ, {"PEDAGOGY_ENGINE_VOICE_FIDELITY": "1"}):
            from backend.services.pedagogy.integration import voice_fidelity_enabled
            self.assertTrue(voice_fidelity_enabled())


class VoiceFidelityRouteTests(unittest.TestCase):
    """Route-level tests for realized.voiceFidelity (flag gate + fail-soft)."""

    _PREVIEW = {
        'engineEnabled': True, 'rawTutorMode': False, 'taskType': 'opinion_gap',
        'correctionPosture': {'mode': 'balanced', 'recastDefault': True, 'elicitationRepeatThreshold': 2},
        'targets': [{'surface': 'la cuenta', 'kind': 'expression', 'feedbackRoute': 'recast_first'}],
    }
    _SESSIONS = [{'student_uid': 's1', 'session_summary': {'target_expression_hits': {'la cuenta': 1}}}]
    _EVENTS = [
        {'session_id': 'sess1', 'event_type': 'student.turn', 'turn_index': 0,
         'payload': {'content': 'quiero la cuenta', 'source': 'realtime'}},
        {'session_id': 'sess1', 'event_type': 'metric.target_expression_hit', 'turn_index': 0,
         'payload': {'expression': 'la cuenta', 'count': 1}},
        {'session_id': 'sess1', 'event_type': 'metric.voice_transcript_lost', 'turn_index': 2,
         'payload': {'source': 'realtime'}},
    ]

    def _app(self, *, events_raise=False):
        class _Db:
            def list_assignment_practice_sessions(self, _aid):
                return VoiceFidelityRouteTests._SESSIONS

            def list_assignment_learning_events(self, _aid, event_types=None):
                if events_raise:
                    raise RuntimeError('events boom')
                return VoiceFidelityRouteTests._EVENTS

        app = Flask(__name__)
        app.secret_key = 'test'
        app.register_blueprint(create_curriculum_admin_blueprint(RouteDeps(
            db=_Db(), firebase_auth=None,
            get_current_user_uid=lambda: (session.get('user') or {}).get('uid'),
            get_openai_client=lambda: None, get_assessment=lambda: {},
            compute_results=lambda *a, **k: {}, get_proficiency_description=lambda *a, **k: {},
            login_required=_passthrough, get_user_proficiency_context=lambda **_: '',
            build_system_prompt=lambda _c: '', get_school_request_context=lambda: None,
            set_active_school_membership=lambda *a, **k: None,
            allowed_learning_locales={'es-ES'}, allowed_minigame_types=set(),
            supported_ui_languages={'en'}, audit_logger=None,
        )))
        return app

    def _patches(self, env):
        return [
            mock.patch.dict(os.environ, env),
            mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access'),
            mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user', return_value={}),
            mock.patch('backend.routes.curriculum_admin.compile_prompt_plan', return_value=object()),
            mock.patch('backend.routes.curriculum_admin.serialize_plan_preview',
                       return_value=dict(self._PREVIEW)),
        ]

    def test_flag_on_attaches_voice_fidelity(self):
        with contextlib.ExitStack() as stack:
            for p in self._patches({
                    'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                    'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1',
                    'PEDAGOGY_ENGINE_VOICE_FIDELITY': '1'}):
                stack.enter_context(p)
            client = self._app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        vf = resp.get_json()['planPreview']['realized']['voiceFidelity']
        self.assertEqual(vf['modalitySplit'], {'voice': 1, 'text': 0, 'unknown': 0})
        self.assertEqual(vf['dropoutTurns'], 1)

    def test_flag_off_no_voice_fidelity_key(self):
        with contextlib.ExitStack() as stack:
            for p in self._patches({
                    'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                    'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1',
                    'PEDAGOGY_ENGINE_VOICE_FIDELITY': ''}):
                stack.enter_context(p)
            client = self._app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        realized = resp.get_json()['planPreview']['realized']
        self.assertNotIn('voiceFidelity', realized)

    def test_fail_soft_does_not_null_realized(self):
        with contextlib.ExitStack() as stack:
            for p in self._patches({
                    'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                    'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1',
                    'PEDAGOGY_ENGINE_VOICE_FIDELITY': '1'}):
                stack.enter_context(p)
            client = self._app(events_raise=True).test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        realized = resp.get_json()['planPreview']['realized']
        self.assertIsNotNone(realized)
        self.assertIn('perTarget', realized)
        self.assertIsNone(realized['voiceFidelity'])

class ErasureHonestyFlagTestCase(unittest.TestCase):
    def test_default_off(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            from backend.services.pedagogy.integration import erasure_honesty_enabled
            self.assertFalse(erasure_honesty_enabled())

    def test_on_when_truthy(self):
        with mock.patch.dict(os.environ, {"PEDAGOGY_ENGINE_ERASURE_HONESTY": "1"}):
            from backend.services.pedagogy.integration import erasure_honesty_enabled
            self.assertTrue(erasure_honesty_enabled())


class ErasureMeterRouteTests(unittest.TestCase):
    """Route-level tests for realized.erasureMeter (YL D5: flag gate + fail-soft)."""

    _PREVIEW = {
        'engineEnabled': True, 'rawTutorMode': False, 'taskType': 'opinion_gap',
        'correctionPosture': {'mode': 'balanced', 'recastDefault': True, 'elicitationRepeatThreshold': 2},
        'targets': [{'surface': 'la cuenta', 'kind': 'expression', 'feedbackRoute': 'recast_first'}],
    }
    _SESSIONS = [{'student_uid': 's1', 'session_summary': {'target_expression_hits': {'la cuenta': 1}}}]
    # One blind voice recast (no transcript-side error at the student turn).
    _EVENTS = [
        {'session_id': 'sess1', 'event_type': 'student.turn', 'turn_index': 0,
         'payload': {'content': 'quiero la cuenta', 'source': 'realtime'}},
        {'session_id': 'sess1', 'event_type': 'feedback.recast', 'turn_index': 1,
         'payload': {'eventType': 'feedback.recast'}},
    ]

    def _app(self, *, events_raise=False):
        class _Db:
            def list_assignment_practice_sessions(self, _aid):
                return ErasureMeterRouteTests._SESSIONS

            def list_assignment_learning_events(self, _aid, event_types=None):
                if events_raise:
                    raise RuntimeError('events boom')
                return ErasureMeterRouteTests._EVENTS

        app = Flask(__name__)
        app.secret_key = 'test'
        app.register_blueprint(create_curriculum_admin_blueprint(RouteDeps(
            db=_Db(), firebase_auth=None,
            get_current_user_uid=lambda: (session.get('user') or {}).get('uid'),
            get_openai_client=lambda: None, get_assessment=lambda: {},
            compute_results=lambda *a, **k: {}, get_proficiency_description=lambda *a, **k: {},
            login_required=_passthrough, get_user_proficiency_context=lambda **_: '',
            build_system_prompt=lambda _c: '', get_school_request_context=lambda: None,
            set_active_school_membership=lambda *a, **k: None,
            allowed_learning_locales={'es-ES'}, allowed_minigame_types=set(),
            supported_ui_languages={'en'}, audit_logger=None,
        )))
        return app

    def _patches(self, env):
        return [
            mock.patch.dict(os.environ, env),
            mock.patch('backend.routes.curriculum_admin._require_assignment_teacher_access'),
            mock.patch('backend.routes.curriculum_admin.resolve_assignment_bootstrap_for_user', return_value={}),
            mock.patch('backend.routes.curriculum_admin.compile_prompt_plan', return_value=object()),
            mock.patch('backend.routes.curriculum_admin.serialize_plan_preview',
                       return_value=dict(self._PREVIEW)),
        ]

    def test_flag_on_attaches_erasure_meter(self):
        with contextlib.ExitStack() as stack:
            for p in self._patches({
                    'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                    'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1',
                    'PEDAGOGY_ENGINE_ERASURE_HONESTY': '1'}):
                stack.enter_context(p)
            client = self._app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        meter = resp.get_json()['planPreview']['realized']['erasureMeter']
        self.assertEqual(meter['recasts']['voice'], {'total': 1, 'blind': 1, 'blindRate': 1.0})
        self.assertIsNone(meter['asrErasureSignal'])  # no text recasts in fixture

    def test_flag_off_no_erasure_meter_key(self):
        with contextlib.ExitStack() as stack:
            for p in self._patches({
                    'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                    'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1',
                    'PEDAGOGY_ENGINE_ERASURE_HONESTY': ''}):
                stack.enter_context(p)
            client = self._app().test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        realized = resp.get_json()['planPreview']['realized']
        self.assertNotIn('erasureMeter', realized)

    def test_fail_soft_does_not_null_realized(self):
        with contextlib.ExitStack() as stack:
            for p in self._patches({
                    'PEDAGOGY_ENGINE_TEACHER_PREVIEW': '1',
                    'PEDAGOGY_ENGINE_ALIGNMENT_VIEW': '1',
                    'PEDAGOGY_ENGINE_ERASURE_HONESTY': '1'}):
                stack.enter_context(p)
            client = self._app(events_raise=True).test_client()
            _login(client)
            resp = client.get('/api/teacher/assignments/a1/plan-preview?realized=1')
        self.assertEqual(resp.status_code, 200)
        realized = resp.get_json()['planPreview']['realized']
        self.assertIsNotNone(realized)
        self.assertIn('perTarget', realized)
        self.assertIsNone(realized['erasureMeter'])

