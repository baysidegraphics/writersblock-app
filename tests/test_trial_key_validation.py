"""Trial key entry compatibility, without provider or account side effects."""
import unittest
from core.trial_workspace import valid_gemini_api_key
from streamlit.testing.v1 import AppTest

class TrialKeyValidation(unittest.TestCase):
    def test_current_and_legacy_formats(self):
        for key in ('AIza'+'a'*35, 'AQ.'+'a'*50, 'AQ'+'a'*51):
            if '.' in key:
                self.assertFalse(valid_gemini_api_key(key))
            else:
                self.assertTrue(valid_gemini_api_key(key))
                self.assertTrue(valid_gemini_api_key('  '+key+'\n'))
    def test_malformed_input_rejected(self):
        for key in ('',None,'short','a'*513,'a'*25+' b','https://example.com/key','a'*24+'\nX','a'*24+'"'):
            self.assertFalse(valid_gemini_api_key(key))
    def test_form_accepts_both_and_binds_owner(self):
        source = """import streamlit as st
from core.trial_workspace import key_control
st.session_state['demo_user_row']={'id':'trial-owner'}
key_control(st)
"""
        for key in ('AIza'+'a'*35,'AQ'+'a'*51):
            app=AppTest.from_string(source).run()
            app.text_input[0].input(key)
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertFalse(app.error)
            self.assertEqual(app.session_state['_wbs_trial_gemini_key'],key)
            self.assertEqual(app.session_state['_wbs_trial_key_owner'],'trial-owner')
    def test_invalid_form_does_not_replace_credential(self):
        source = """import streamlit as st
from core.trial_workspace import key_control
st.session_state['demo_user_row']={'id':'trial-owner'}
key_control(st)
"""
        app=AppTest.from_string(source).run()
        app.text_input[0].input('not a key')
        app.button[0].click().run()
        self.assertTrue(app.error)
        self.assertNotIn('_wbs_trial_gemini_key',app.session_state)

class CustomerOnboardingValidation(unittest.TestCase):
    def test_google_confirms_current_and_legacy_keys(self):
        from core.customer_onboarding import validate_key
        from types import SimpleNamespace
        for key in ('AIza'+'a'*35,'AQ'+'a'*51):
            seen={}
            def factory(**kwargs):
                seen.update(kwargs)
                return SimpleNamespace(models=SimpleNamespace(list=lambda **kw:iter(['model'])),close=lambda:None)
            self.assertEqual(validate_key(key,factory),key)
            self.assertEqual(seen['api_key'],key)
    def test_google_rejection_does_not_connect_account(self):
        from core.customer_onboarding import connect
        def reject(**kwargs):raise RuntimeError('Rejected by Google')
        state={}
        with self.assertRaises(ValueError):connect(state,'owner','AQ'+'a'*51,reject)
        self.assertEqual(state,{})

if __name__=='__main__':unittest.main()
