from django.test import TestCase
from django.urls import reverse

from .models import Task


class TaskManagementTests(TestCase):
    def setUp(self):
        self.task = Task.objects.create(
            title='Prepare project brief',
            description='Write the first draft',
            priority=Task.Priority.HIGH,
        )

    def test_homepage_renders_task_overview(self):
        response = self.client.get(reverse('tasks:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Small steps add up.')
        self.assertContains(response, 'Prepare project brief')

    def test_dashboard_shows_tasks_and_search_filters(self):
        response = self.client.get(reverse('tasks:task_list'), {'q': 'project'})
        self.assertContains(response, 'Prepare project brief')

        response = self.client.get(reverse('tasks:task_list'), {'q': 'not found'})
        self.assertNotContains(response, 'Prepare project brief')

    def test_dashboard_filters_by_status_and_priority(self):
        response = self.client.get(
            reverse('tasks:task_list'),
            {'status': 'pending', 'priority': 'high'},
        )
        self.assertContains(response, 'Prepare project brief')

        self.task.completed = True
        self.task.save()
        response = self.client.get(
            reverse('tasks:task_list'),
            {'status': 'pending', 'priority': 'high'},
        )
        self.assertNotContains(response, 'Prepare project brief')

    def test_task_can_be_created_and_updated(self):
        response = self.client.post(
            reverse('tasks:task_create'),
            {'title': 'Book a meeting', 'description': '', 'priority': 'normal', 'due_date': ''},
        )
        self.assertRedirects(response, reverse('tasks:task_list'))
        self.assertTrue(Task.objects.filter(title='Book a meeting').exists())

        response = self.client.post(
            reverse('tasks:task_update', args=[self.task.pk]),
            {'title': 'Updated brief', 'description': '', 'priority': 'low', 'due_date': ''},
        )
        self.assertRedirects(response, reverse('tasks:task_list'))
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Updated brief')

    def test_task_can_be_completed_and_deleted(self):
        response = self.client.post(reverse('tasks:task_toggle', args=[self.task.pk]))
        self.assertRedirects(response, reverse('tasks:task_list'))
        self.task.refresh_from_db()
        self.assertTrue(self.task.completed)

        response = self.client.post(reverse('tasks:task_delete', args=[self.task.pk]))
        self.assertRedirects(response, reverse('tasks:task_list'))
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())
