#if SITE
import Sparkle

/// Aggiornamenti della variante `site` con Sparkle: feed, chiave pubblica e installatore per la sandbox
/// sono in `Info.plist`. La variante `store` non compila questo file: la aggiorna il Mac App Store.
enum Updater {
    private static let controller = SPUStandardUpdaterController(
        startingUpdater: true, updaterDelegate: nil, userDriverDelegate: nil)

    static func start() { _ = controller }
    static func check() { controller.checkForUpdates(nil) }
}
#endif
