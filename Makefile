PYTHON ?= python3
export PYTHONPATH := $(CURDIR)/src$(if $(PYTHONPATH),:$(PYTHONPATH))
.PHONY: check-themes check-printer-wizard check-printer-installation-backend check-namespace-modal-ghost check-shortcut-visuals check-namespace-drop-prompt check-printers-shell check-namespace-rearrange check-dnd-feel check-popup-dismissal check-gtk-scrollbars check-accessibility check-scrollbar-tracks check-control-panel-layout check-command-buttons check test check-ui check-menu-seams check-sprint-controls check-computer-view check-mouse check-pointer-catalog check-selection-details check-control-panel check-sounds check-multimedia check-volume-popup check-fonts stage reference-plan native
native:
	$(PYTHON) dev/build_native.py
check:
	$(PYTHON) dev/check.py
test:
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) -m compileall -q tools dev src
check-menu-seams:
	GDK_BACKEND=x11 xvfb-run -a $(PYTHON) dev/check_menu_seams.py
check-sprint-controls:
	$(PYTHON) dev/run_sprint_checks.py --python "$(PYTHON)"
check-computer-view:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_computer_view.py
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_computer_view.py
check-selection-details:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_selection_details.py
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_selection_details.py
check-mouse:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_mouse.py --output private/screenshots/mouse-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_mouse.py --output private/screenshots/mouse-$$(date +%s%N)-1280
check-pointer-catalog:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_pointer_catalog.py --output private/screenshots/pointers-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_pointer_catalog.py --output private/screenshots/pointers-$$(date +%s%N)-1280
check-control-panel:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_control_panel.py --output private/screenshots/control-panel-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_control_panel.py --output private/screenshots/control-panel-$$(date +%s%N)-1280
check-ui: check-themes check-printer-wizard check-namespace-modal-ghost check-shortcut-visuals check-namespace-drop-prompt check-namespace-rearrange check-printers-shell check-dnd-feel check-popup-dismissal check-gtk-scrollbars check-accessibility check-scrollbar-tracks check-control-panel-layout check-command-buttons check-fonts check-multimedia check-volume-popup check-sounds check-control-panel check-pointer-catalog check-mouse check-menu-seams check-sprint-controls check-computer-view check-selection-details
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_folder_windows.py
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_folder_windows.py
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_file_dialogs.py
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_file_dialogs.py
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_reference_ui.py
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_reference_ui.py --size 1280x720
stage:
	$(PYTHON) dev/stage_xfce.py
reference-plan:
	$(PYTHON) tools/reference_vm.py --iso "$(HOME)/Downloads/Windows 95C.iso"

check-sounds:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_sounds.py --output private/screenshots/sounds-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_sounds.py --output private/screenshots/sounds-$$(date +%s%N)-1280

check-multimedia:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_multimedia.py --output private/screenshots/multimedia-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_multimedia.py --output private/screenshots/multimedia-$$(date +%s%N)-1280

check-volume-popup:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_volume_popup.py --output private/screenshots/volume-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_volume_popup.py --output private/screenshots/volume-$$(date +%s%N)-1280

check-fonts:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_fonts.py --output private/screenshots/fonts-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_fonts.py --output private/screenshots/fonts-$$(date +%s%N)-1280

check-command-buttons:
	$(PYTHON) dev/check_command_buttons.py --output private/screenshots/command-buttons-$$(date +%s%N)-800 --size 800x600
	$(PYTHON) dev/check_command_buttons.py --output private/screenshots/command-buttons-$$(date +%s%N)-1280 --size 1280x720

check-control-panel-layout:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/research/check_control_panel_layout.py --output private/screenshots/control-layout-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/research/check_control_panel_layout.py --output private/screenshots/control-layout-$$(date +%s%N)-1280

check-scrollbar-tracks:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_scrollbar_tracks.py --output private/screenshots/scrollbar-tracks-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_scrollbar_tracks.py --output private/screenshots/scrollbar-tracks-$$(date +%s%N)-1280

check-accessibility:
	GDK_BACKEND=x11 $(PYTHON) dev/check_accessibility.py --resolution 800x600 --output private/screenshots/accessibility-$$(date +%s%N)-800
	GDK_BACKEND=x11 $(PYTHON) dev/check_accessibility.py --resolution 1280x800 --output private/screenshots/accessibility-$$(date +%s%N)-1280

check-popup-dismissal:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_popup_dismissal.py --output private/screenshots/popup-dismissal-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_popup_dismissal.py --output private/screenshots/popup-dismissal-$$(date +%s%N)-1280

check-gtk-scrollbars:
	GDK_BACKEND=x11 GDK_SCALE=1 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_gtk_scrollbars.py --output private/screenshots/gtk-scrollbars-$$(date +%s%N)-800-1x
	GDK_BACKEND=x11 GDK_SCALE=1 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_gtk_scrollbars.py --output private/screenshots/gtk-scrollbars-$$(date +%s%N)-1280-1x
	GDK_BACKEND=x11 GDK_SCALE=2 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_gtk_scrollbars.py --output private/screenshots/gtk-scrollbars-$$(date +%s%N)-800-2x
	GDK_BACKEND=x11 GDK_SCALE=2 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_gtk_scrollbars.py --output private/screenshots/gtk-scrollbars-$$(date +%s%N)-1280-2x

check-dnd-feel:
	GDK_BACKEND=x11 $(PYTHON) dev/check_dnd_feel.py --resolution 800x600 --output private/screenshots/dnd-feel-$$(date +%s%N)-800
	GDK_BACKEND=x11 $(PYTHON) dev/check_dnd_feel.py --resolution 1280x800 --output private/screenshots/dnd-feel-$$(date +%s%N)-1280

check-printers-shell:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_printers_shell.py --output private/screenshots/printers-shell-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_printers_shell.py --output private/screenshots/printers-shell-$$(date +%s%N)-1280

check-namespace-rearrange:
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_namespace_rearrange.py --output private/screenshots/namespace-rearrange-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_namespace_rearrange.py --output private/screenshots/namespace-rearrange-$$(date +%s%N)-1280

check-shortcut-visuals:
	$(PYTHON) dev/check_shortcut_visuals.py --profile classic --output private/screenshots/shortcut-visuals-$$(date +%s%N)-classic
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_shortcut_visuals.py --profile ie4 --shell --output private/screenshots/shortcut-visuals-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_shortcut_visuals.py --profile ie4 --shell --output private/screenshots/shortcut-visuals-$$(date +%s%N)-1280

check-namespace-drop-prompt:
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_namespace_drop_prompt.py --output private/screenshots/namespace-drop-prompt-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_namespace_drop_prompt.py --output private/screenshots/namespace-drop-prompt-$$(date +%s%N)-1280

check-namespace-modal-ghost:
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_namespace_modal_ghost.py --output private/screenshots/modal-ghost-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_namespace_modal_ghost.py --output private/screenshots/modal-ghost-$$(date +%s%N)-1280

check-themes:
	$(PYTHON) dev/check_themes.py --palette truecolor --size 800x600 --output private/screenshots/themes-truecolor-$$(date +%s%N)-800
	$(PYTHON) dev/check_themes.py --palette truecolor --size 1280x720 --output private/screenshots/themes-truecolor-$$(date +%s%N)-1280
	$(PYTHON) dev/check_themes.py --palette 256 --size 800x600 --output private/screenshots/themes-256-$$(date +%s%N)-800
	$(PYTHON) dev/check_themes.py --palette 256 --size 1280x720 --output private/screenshots/themes-256-$$(date +%s%N)-1280

check-printer-wizard:
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_printer_wizard.py --output private/screenshots/printer-wizard-$$(date +%s%N)-800
	GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_printer_wizard.py --output private/screenshots/printer-wizard-$$(date +%s%N)-1280

check-printer-installation-backend:
	$(PYTHON) dev/check_printer_installation_backend.py --owned-guest-service --output private/screenshots/printer-installation-$$(date +%s%N)

.PHONY: check-theme-customization check-theme-appearance check-screen-saver check-theme-import
check-ui: check-theme-customization check-theme-appearance check-screen-saver check-theme-import
check-theme-customization:
	$(PYTHON) dev/check_theme_customization.py --size 800x600 --output private/screenshots/theme-customization-$$(date +%s%N)-800
	$(PYTHON) dev/check_theme_customization.py --size 1280x720 --output private/screenshots/theme-customization-$$(date +%s%N)-1280
check-theme-appearance:
	$(PYTHON) dev/check_theme_appearance.py --size 800x600 --output private/screenshots/theme-appearance-$$(date +%s%N)-800
	$(PYTHON) dev/check_theme_appearance.py --size 1280x720 --output private/screenshots/theme-appearance-$$(date +%s%N)-1280
check-screen-saver:
	$(PYTHON) dev/check_screen_saver.py --size 800x600 --output private/screenshots/saver-ui-$$(date +%s%N)-800
	$(PYTHON) dev/check_screen_saver.py --size 1280x720 --output private/screenshots/saver-ui-$$(date +%s%N)-1280
check-theme-import:
	$(PYTHON) dev/run_theme_import_checks.py

.PHONY: prepare-assets check-asset-cache
prepare-assets:
	$(PYTHON) tools/prepare_assets.py --report private/asset-stage-cache/reports/build-$$(date +%s%N).json
check-asset-cache:
	$(PYTHON) -m unittest discover -s tests -p 'test_asset*.py' -q

.PHONY: check-addremove-unit check-addremove-ui
check-ui: check-addremove-unit check-addremove-ui
check-addremove-unit:
	$(PYTHON) -m unittest discover -s tests -p 'test_addremove*.py' -q
	$(PYTHON) -m unittest discover -s tests -p 'test_package_service.py' -q
# No package writes; genuine active-desktop installation is a separate guest gate.
check-addremove-ui:
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_addremove.py --output private/screenshots/check_addremove-$$(date +%s%N)-800x600
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_addremove_transactions.py --output private/screenshots/check_addremove_transactions-$$(date +%s%N)-800x600
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_addremove.py --output private/screenshots/check_addremove-$$(date +%s%N)-1280x720
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_addremove_transactions.py --output private/screenshots/check_addremove_transactions-$$(date +%s%N)-1280x720
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_addremove_dynamic.py --profile classic --output private/screenshots/addremove-native-classic-$$(date +%s%N)-800x600
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x1024x24' $(PYTHON) dev/check_addremove_dynamic.py --large --profile classic --output private/screenshots/addremove-native-classic-$$(date +%s%N)-1280x1024
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_addremove_dynamic.py --profile ie4 --output private/screenshots/addremove-native-ie4-$$(date +%s%N)-800x600
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x1024x24' $(PYTHON) dev/check_addremove_dynamic.py --large --profile ie4 --output private/screenshots/addremove-native-ie4-$$(date +%s%N)-1280x1024
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_addremove_dynamic.py --profile plus --output private/screenshots/addremove-native-plus-$$(date +%s%N)-800x600
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x1024x24' $(PYTHON) dev/check_addremove_dynamic.py --large --profile plus --output private/screenshots/addremove-native-plus-$$(date +%s%N)-1280x1024

.PHONY: check-event-viewer
check-event-viewer:
	$(PYTHON) -m unittest discover -s tests -p 'test_event*.py' -q
	$(PYTHON) -m unittest discover -s tests -p 'test_log_sources.py' -q
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_event_viewer.py --output private/screenshots/event-viewer-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_event_viewer.py --output private/screenshots/event-viewer-$$(date +%s%N)-1280

.PHONY: check-setup-unit check-setup-ui
check-setup-unit:
	$(PYTHON) -m unittest discover -s tests -p 'test_deb*.py' -q
	$(PYTHON) -m unittest discover -s tests -p 'test_setup_wizard.py' -q
	$(PYTHON) -m unittest discover -s tests -p 'test_local_installer.py' -q
check-setup-ui:
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_setup_wizard.py --output private/screenshots/setup-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x1024x24' $(PYTHON) dev/check_setup_wizard.py --output private/screenshots/setup-$$(date +%s%N)-1280

.PHONY: check-taskbar-unit check-taskbar-ui check-menu-pointer
check-ui: check-taskbar-unit check-taskbar-ui check-menu-pointer
check-taskbar-unit:
	$(PYTHON) -m unittest discover -s tests -p 'test_taskbar_preferences.py' -q
	$(PYTHON) -m unittest discover -s tests -p 'test_file_associations.py' -q
check-taskbar-ui:
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_taskbar_stacking.py --output private/screenshots/taskbar-stacking-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x1024x24' $(PYTHON) dev/check_taskbar_stacking.py --dpi 120 --output private/screenshots/taskbar-stacking-$$(date +%s%N)-120dpi
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_taskbar_tabs.py --output private/screenshots/taskbar-tabs-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x1024x24' $(PYTHON) dev/check_taskbar_tabs.py --output private/screenshots/taskbar-tabs-$$(date +%s%N)-1280
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_taskbar.py --output private/screenshots/taskbar-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x1024x24' $(PYTHON) dev/check_taskbar.py --output private/screenshots/taskbar-$$(date +%s%N)-1280
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_file_associations.py --output private/screenshots/file-associations-$$(date +%s%N)-800
check-menu-pointer:
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_menu_pointer.py --output private/screenshots/menu-pointer-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x1024x24' $(PYTHON) dev/check_menu_pointer.py --output private/screenshots/menu-pointer-$$(date +%s%N)-1280
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_menu_pointer.py --dpi 120 --output private/screenshots/menu-pointer-$$(date +%s%N)-120dpi

.PHONY: check-focus check-focus-extended
check-focus:
	$(PYTHON) dev/run_focus_checks.py --python "$(PYTHON)" --output private/screenshots/focus-$$(date +%s%N)
check-focus-extended:
	$(PYTHON) dev/run_focus_checks.py --python "$(PYTHON)" --extended --output private/screenshots/focus-extended-$$(date +%s%N)

.PHONY: check-start-customization check-taskbar-commands check-recycle-sound
check-start-customization:
	$(PYTHON) -m unittest discover -s tests -p 'test_start_customization.py' -q
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_start_customization.py --output private/screenshots/start-customization-$$(date +%s%N)-800
check-taskbar-commands:
	$(PYTHON) -m unittest discover -s tests -p 'test_taskbar_commands.py' -q
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_taskbar_commands.py --output private/screenshots/taskbar-commands-$$(date +%s%N)-800
check-recycle-sound:
	$(PYTHON) -m unittest discover -s tests -p 'test_recycle_sound.py' -q
check-ui: check-start-customization check-taskbar-commands check-recycle-sound

.PHONY: check-calculator check-minesweeper check-accessory-fidelity
check-calculator:
	$(PYTHON) -m unittest discover -s tests -p 'test_calculator*.py' -q
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_calculator_menus.py --output private/screenshots/calculator-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_calculator_menus.py --output private/screenshots/calculator-$$(date +%s%N)-1280
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_calculator_menu_tracking.py --output private/screenshots/calculator-tracking-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x720x24' $(PYTHON) dev/check_calculator_menu_tracking.py --output private/screenshots/calculator-tracking-$$(date +%s%N)-1280
check-minesweeper:
	$(PYTHON) -m unittest discover -s tests -p 'test_minesweeper*.py' -q
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 800x600x24' $(PYTHON) dev/check_minesweeper_fidelity.py --output private/screenshots/minesweeper-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY GDK_BACKEND=x11 xvfb-run -a -s '-screen 0 1280x960x24' $(PYTHON) dev/check_minesweeper_fidelity.py --output private/screenshots/minesweeper-$$(date +%s%N)-1280
check-accessory-fidelity: check-calculator check-minesweeper
check-ui: check-accessory-fidelity

.PHONY: check-accessory-activation
check-accessory-activation:
	env -u WAYLAND_DISPLAY $(PYTHON) dev/check_accessory_activation.py --size 800x600 --output private/screenshots/accessory-activation-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY $(PYTHON) dev/check_accessory_activation.py --size 1280x720 --output private/screenshots/accessory-activation-$$(date +%s%N)-1280
check-accessory-fidelity: check-accessory-activation

.PHONY: check-cpl-activation
check-cpl-activation:
	env -u WAYLAND_DISPLAY $(PYTHON) dev/check_cpl_activation.py --size 800x600 --output private/screenshots/cpl-activation-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY $(PYTHON) dev/check_cpl_activation.py --size 1280x720 --output private/screenshots/cpl-activation-$$(date +%s%N)-1280
check-accessory-fidelity: check-cpl-activation

.PHONY: check-start-cancel-focus
check-start-cancel-focus:
	env -u WAYLAND_DISPLAY $(PYTHON) dev/check_start_cancel_focus.py --size 800x600 --output private/screenshots/start-cancel-$$(date +%s%N)-800
	env -u WAYLAND_DISPLAY $(PYTHON) dev/check_start_cancel_focus.py --size 1280x720 --output private/screenshots/start-cancel-$$(date +%s%N)-1280
check-ui: check-start-cancel-focus


.PHONY: check-event-console
check-ui: check-event-console
check-event-console:
	$(PYTHON) dev/check_event_console.py --size 800x600 --output private/screenshots/event-console-$$(date +%s%N)-800
	$(PYTHON) dev/check_event_console.py --size 1280x720 --output private/screenshots/event-console-$$(date +%s%N)-1280


.PHONY: check-system-menu
check-ui: check-system-menu
check-system-menu:
	$(PYTHON) dev/check_system_menu.py --output private/screenshots/system-menu-$$(date +%s%N)
	$(PYTHON) dev/check_system_menu_input.py --size 800x600 --output private/screenshots/system-menu-input-$$(date +%s%N)-800
	$(PYTHON) dev/check_system_menu_input.py --size 1280x720 --output private/screenshots/system-menu-input-$$(date +%s%N)-1280

.PHONY: check-cpl-parity
check-cpl-parity:
	$(PYTHON) dev/check_cpl_parity.py --output private/screenshots/cpl-parity-$$(date +%s%N)

check-ui: check-cpl-parity

.PHONY: check-regional-formats
check-regional-formats:
	$(PYTHON) dev/check_regional_formats.py --output private/screenshots/regional-formats-$$(date +%s%N)

check-cpl-parity: check-regional-formats

.PHONY: check-gtk-geometry
check-gtk-geometry:
	$(PYTHON) dev/check_gtk_geometry.py

check-cpl-parity: check-gtk-geometry

.PHONY: check-add-fonts check-font-session
check-add-fonts:
	$(PYTHON) dev/check_add_fonts.py --size 800x600 --output private/screenshots/add-fonts-$$(date +%s%N)-800
	$(PYTHON) dev/check_add_fonts.py --size 1280x720 --output private/screenshots/add-fonts-$$(date +%s%N)-1280
check-font-session:
	$(PYTHON) dev/check_font_session.py --output private/screenshots/font-session-$$(date +%s%N).json
check-fonts: check-add-fonts check-font-session

.PHONY: check-explorer-edit-menu
check-explorer-edit-menu:
	$(PYTHON) dev/check_explorer_edit_menu.py --size 800x600 --output private/screenshots/explorer-edit-$$(date +%s%N)-800.json
	$(PYTHON) dev/check_explorer_edit_menu.py --size 1280x720 --output private/screenshots/explorer-edit-$$(date +%s%N)-1280.json

.PHONY: check-file-drag
check-file-drag:
	$(PYTHON) dev/check_file_drag.py --size 800x600 --output private/screenshots/file-drag-$$(date +%s%N)-800.json
	$(PYTHON) dev/check_file_drag.py --size 1280x720 --output private/screenshots/file-drag-$$(date +%s%N)-1280.json
check-ui: check-file-drag

.PHONY: check-theme-colors
check-ui: check-theme-colors
check-theme-colors:
	$(PYTHON) dev/check_theme_colors.py --output private/theme-color-check-$$(date +%s%N)

.PHONY: check-canvas-activation
check-ui: check-canvas-activation
check-canvas-activation:
	$(PYTHON) dev/check_canvas_activation.py --assets private/shell-assets --output private/canvas-focus-800-$$(date +%s%N)
	$(PYTHON) dev/check_canvas_activation.py --assets private/shell-assets --size 1280x720 --output private/canvas-focus-1280-$$(date +%s%N)
	$(PYTHON) dev/check_canvas_activation.py --assets private/shell-assets --task-clicks --output private/canvas-task-800-$$(date +%s%N)
	$(PYTHON) dev/check_canvas_activation.py --assets private/shell-assets --task-clicks --size 1280x720 --output private/canvas-task-1280-$$(date +%s%N)


EXPLORER_BAND_ASSETS ?= private/shell-assets
EXPLORER_BAND_SOURCE ?= src
.PHONY: check-explorer-band-colors
check-ui: check-explorer-band-colors
check-explorer-band-colors:
	$(PYTHON) dev/check_explorer_band_colors.py --source $(EXPLORER_BAND_SOURCE) --assets $(EXPLORER_BAND_ASSETS) --output private/explorer-band-check-$$(date +%s%N)

.PHONY: check-window-caption
WINDOW_CAPTION_SOURCE ?= src
WINDOW_CAPTION_ASSETS ?= private/shell-assets
WINDOW_CAPTION_REFERENCE_ROOT ?= .
check-ui: check-window-caption
check-window-caption:
	$(PYTHON) dev/check_window_caption.py --source $(WINDOW_CAPTION_SOURCE) --assets $(WINDOW_CAPTION_ASSETS) --reference-root $(WINDOW_CAPTION_REFERENCE_ROOT) --output private/window-caption-check-$$(date +%s%N)

.PHONY: check-icon-stretch
ICON_STRETCH_SOURCE ?= src
ICON_STRETCH_ASSETS ?= private/shell-assets
ICON_STRETCH_REFERENCE_ROOT ?= .
check-ui: check-icon-stretch
check-icon-stretch:
	$(PYTHON) dev/check_icon_stretch.py --source $(ICON_STRETCH_SOURCE) --assets $(ICON_STRETCH_ASSETS) --reference-root $(ICON_STRETCH_REFERENCE_ROOT) --output private/icon-stretch-check-$$(date +%s%N)

.PHONY: check-explorer-layout-consumer
EXPLORER_LAYOUT_SOURCE ?= src
EXPLORER_LAYOUT_ASSETS ?= private/shell-assets
EXPLORER_LAYOUT_REFERENCE_ROOT ?= .
check-ui: check-explorer-layout-consumer
check-explorer-layout-consumer:
	$(PYTHON) dev/check_explorer_client_allocations.py --source "$(EXPLORER_LAYOUT_SOURCE)" --assets "$(EXPLORER_LAYOUT_ASSETS)" --reference-root "$(EXPLORER_LAYOUT_REFERENCE_ROOT)" --realized-native --output "$(EXPLORER_LAYOUT_REFERENCE_ROOT)/private/explorer-layout-consumer-$$(date +%s%N)"

.PHONY: check-explorer-control-fonts
EXPLORER_FONT_SOURCE ?= src
EXPLORER_FONT_ASSETS ?= private/shell-assets
EXPLORER_FONT_REFERENCE_ROOT ?= .
check-ui: check-explorer-control-fonts
check-explorer-control-fonts:
	$(PYTHON) dev/check_explorer_font_runtime.py --source "$(EXPLORER_FONT_SOURCE)" --assets "$(EXPLORER_FONT_ASSETS)" --reference-root "$(EXPLORER_FONT_REFERENCE_ROOT)" --output "$(EXPLORER_FONT_REFERENCE_ROOT)/private/explorer-control-fonts-$$(date +%s%N)"

.PHONY: check-explorer-font-ownership
check-ui: check-explorer-font-ownership
check-explorer-font-ownership:
	$(PYTHON) dev/check_explorer_font_ownership.py --source "$(EXPLORER_FONT_SOURCE)" --assets "$(EXPLORER_FONT_ASSETS)" --reference-root "$(EXPLORER_FONT_REFERENCE_ROOT)" --output "$(EXPLORER_FONT_REFERENCE_ROOT)/private/explorer-font-ownership-$$(date +%s%N)"

.PHONY: check-theme-consumers
check-ui: check-theme-consumers
check-theme-consumers:
	$(PYTHON) tools/theme_consumer_audit.py

.PHONY: check-control-reuse install-control-hooks
check: check-control-reuse
check-ui: check-control-reuse
check-control-reuse:
	$(PYTHON) tools/check_control_reuse.py
install-control-hooks:
	@test -z "$$(git config --get core.hooksPath)" || test "$$(git config --get core.hooksPath)" = .githooks
	git config extensions.worktreeConfig true
	git config --worktree core.hooksPath .githooks

.PHONY: audit-gtk-themes check-gtk-theme-new
check: check-gtk-theme-new
check-ui: check-gtk-theme-new
check-gtk-theme-new:
	$(PYTHON) tools/audit_gtk_usage.py --new
audit-gtk-themes:
	$(PYTHON) tools/audit_gtk_usage.py --output private/gtk-audit-$$(date +%s%N).json
