from django.contrib.auth.mixins import UserPassesTestMixin

class WriterRequiredMixin(UserPassesTestMixin):
    """
    Mixin that requires the user to be a writer.
    """

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_writer

class EditorRequiredMixin(UserPassesTestMixin):
    """
    Mixin that requires the user to be an editor.
    """

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_editor
       