from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import UserPreference

class IntroReplayTests(TestCase):
    def test_complete_scene_theme_pool_is_packaged(self):
        from django.contrib.staticfiles import finders
        for scene in range(1,5):
            for theme in ['charcoal','silver','creme']:
                self.assertIsNotNone(finders.find(f'media/linac-intro-scene{scene}-{theme}.webm'))
    def test_anonymous_replay_and_brand_target(self):
        response=self.client.get(reverse('intro_replay'))
        self.assertRedirects(response,reverse('login')+'?intro=replay')
        login=self.client.get(response.url)
        self.assertContains(login,'href="/intro/" aria-label="QA Platform - replay intro"')
        self.assertContains(login,"new URLSearchParams(location.search).get('intro')==='replay'")
        self.assertContains(login,'data-intro-sources')
        for scene in range(1,5):
            for theme in ['charcoal','silver','creme']:
                self.assertContains(login,f'/static/media/linac-intro-scene{scene}-{theme}.webm')
        self.assertContains(login,'setTimeout(failOpen,12000)')
        self.assertNotContains(login,'data-src="/static/media/linac-intro-scene2.webm"')
    def test_authenticated_replay_retains_identity_preferences_and_explicit_force(self):
        user=get_user_model().objects.create_user('intro_fixture')
        self.client.force_login(user)
        for theme in ['silver','creme','charcoal']:
            UserPreference.objects.update_or_create(user=user,defaults={'theme':theme,'background_motion':False})
            response=self.client.get(reverse('intro_replay'))
            self.assertEqual(response.status_code,200)
            self.assertContains(response,f'data-theme="{theme}"')
            self.assertContains(response,'const replay=true')
            self.assertContains(response,'Continue to QA')
            self.assertNotContains(response,'name="password"')
            self.assertEqual(response.wsgi_request.user.pk,user.pk)
            self.assertEqual(int(self.client.session['_auth_user_id']),user.pk)
            self.assertFalse(UserPreference.objects.get(user=user).background_motion)
        self.assertEqual(self.client.post(reverse('intro_replay')).status_code,405)
    def test_failed_login_still_does_not_replay(self):
        response=self.client.post(reverse('login')+'?intro=replay',{'username':'absent','password':'incorrect'})
        self.assertContains(response,'Please enter a correct')
        self.assertNotContains(response,'data-intro-video')
