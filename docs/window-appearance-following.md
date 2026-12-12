# Appearance Following for Settings, SSH, and SFTP Windows

Applies to: macOS settings, SSH and SFTP windows. See [platform support](platform-support.md).

The existing `window-theme` configuration is preserved; no new theme switch is added and user configuration files are not modified automatically.

## Usage

In Settings → Appearance, find Window Theme:

| Option                | Stored value | Global windows                                                                 | SFTP standalone windows and action dialogs            |
| --------------------- | ------------ | ------------------------------------------------------------------------------ | ----------------------------------------------------- |
| Follow Terminal Theme | `auto`       | Based on the brightness of the background in the global terminal configuration | Based on the appearance of the owning terminal window |
| Follow macOS          | `system`     | Follow the system                                                              | Follow the system                                     |
| Light                 | `light`      | Always light                                                                   | Always light                                          |
| Dark                  | `dark`       | Always dark                                                                    | Always dark                                           |

If `system` was previously selected, settings and dialogs staying dark under a dark system is the expected result of that explicit configuration. To follow the terminal theme, select Follow Terminal Theme, then save and reload. With a paired light/dark theme, the core continues to resolve auto as system, as before.

Terminal windows with transparent or native tab title bars keep their existing behavior of adjusting appearance to the terminal background; this change does not rewrite the terminal window's own color rules and does not use the terminal's full palette as form colors.

## Follow Scope

- Settings, SSH Host Manager, and the vault use the application-level appearance and follow the global configuration.
- Text preview/comparison, directory sync, and transfer windows for a specific connection/terminal associate with the source terminal by session/surface. Under auto they update with that terminal and do not change color because another terminal gains focus.
- All-connections transfer windows use the application-level appearance. When the owning terminal no longer exists, standalone action windows fall back to the application-level appearance.
- Same-name confirmation, rename, new directory, delete confirmation, upload/download pickers, the sync directory picker, and in-app file pickers/password prompts for SSH management and the vault explicitly inherit the source window.
- Attached SwiftUI sheets establish a parent-window association when they become the key window; updating an already-open window also syncs its attached sheets.
- System security authentication interfaces such as Touch ID and the Mac login password are still drawn by macOS, and the system-provided authentication UI is not forcibly overridden.

## Implementation Constraints

The shared WindowAppearanceCoordinator only updates NSWindow.appearance. Global configuration changes are applied by AppDelegate; terminal appearance changes are refreshed by notification from TerminalController. Existing windows, hosting views, input drafts, and task models keep their original objects; appearance is not refreshed by re-showing windows, rebuilding rootView, or changing SwiftUI identity.

Native modal dialogs record their source before entering runModal/begin, so a dialog does not look up the wrong source after becoming the key window itself. The source terminal is resolved by a stable surface ID, and native attached dialogs use a weak parent-window reference to avoid windows retaining each other.
