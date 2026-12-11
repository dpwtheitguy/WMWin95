"""Installation wizard navigation, separate from rendering and package effects.

An inspection is not a resolver plan. Only a service-issued plan enables Install.
"""
from dataclasses import dataclass
from win95lx.control_panel.deb_package import DebInfo

@dataclass
class SetupWizard:
    package: DebInfo
    page: str = 'welcome'
    plan_token: str = ''
    busy: bool = False
    database_changes_started: bool = False
    result: str = ''

    @property
    def can_back(self):
        return not self.busy and self.page in ('information', 'ready')

    @property
    def can_cancel(self):
        return self.page not in ('finished', 'cancelled') and not self.database_changes_started

    @property
    def can_install(self):
        return self.page == 'ready' and bool(self.plan_token) and not self.busy

    def next(self):
        if self.busy:
            raise ValueError('Installation is in progress.')
        if self.page == 'welcome':
            self.page = 'information'
        elif self.page == 'information':
            self.page = 'ready'
        else:
            raise ValueError('No next page is available.')

    def back(self):
        if not self.can_back:
            raise ValueError('Back is unavailable.')
        self.page = 'welcome' if self.page == 'information' else 'information'
        # Revisiting the review requires a newly resolved plan.
        self.plan_token = ''

    def reviewed(self, token):
        if self.page != 'ready' or self.busy or not isinstance(token, str) or not token:
            raise ValueError('No valid installation plan is available.')
        self.plan_token = token

    def start(self):
        if not self.can_install:
            raise ValueError('Review the installation plan first.')
        token = self.plan_token
        self.plan_token = ''
        self.page = 'installing'; self.busy = True
        return token

    def progress(self, phase):
        if not self.busy or phase not in ('queued', 'downloading', 'installing'):
            raise ValueError('Invalid installation progress.')
        if phase == 'installing':
            self.database_changes_started = True

    def request_cancel(self):
        if not self.can_cancel:
            raise ValueError('Installation can no longer be cancelled.')
        if self.busy:
            # The service must acknowledge cancellation before closing the wizard.
            self.page = 'cancelling'
        else:
            self.page = 'cancelled'

    def completed(self, state, message):
        if not self.busy or state not in ('done', 'failed', 'cancelled'):
            raise ValueError('Invalid installation result.')
        self.busy = False; self.result = message
        self.page = 'cancelled' if state == 'cancelled' else 'finished'
