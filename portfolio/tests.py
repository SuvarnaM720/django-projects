from django.test import TestCase
from django.urls import reverse


class PortfolioPageTests(TestCase):
    def test_portfolio_homepage_displays_requested_sections(self):
        response = self.client.get(reverse('portfolio:home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'M. Suvarna')
        self.assertContains(response, 'Technical skills')
        self.assertContains(response, 'English to Telugu Translator')
        self.assertContains(response, 'NPTEL Computer Networks')
        self.assertContains(response, '/static/portfolio/css/portfolio.css')
        self.assertContains(response, '/static/portfolio/images/profile.jpg')

    def test_task_homepage_and_dashboard_routes_still_work(self):
        self.assertEqual(self.client.get(reverse('tasks:home')).status_code, 200)
        self.assertEqual(self.client.get(reverse('tasks:task_list')).status_code, 200)
