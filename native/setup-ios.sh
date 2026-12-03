#!/bin/bash
# Dopo "npx cap add ios": codice nativo per gli occhiali, permessi, nome, icona.
set -euo pipefail
cd "$(dirname "$0")"
APP=ios/App/App
cp ios-src/AppDelegate.swift "$APP/AppDelegate.swift"
cp ios-src/CapacitorView.swift "$APP/CapacitorView.swift"
P="$APP/Info.plist"
pb(){ /usr/libexec/PlistBuddy -c "$1" "$P" 2>/dev/null || true; }
pb "Delete :CFBundleDisplayName"; pb "Add :CFBundleDisplayName string A51"
pb "Delete :NSMicrophoneUsageDescription"; pb "Add :NSMicrophoneUsageDescription string Serve per far ballare il rave sulla musica che senti intorno (modalità microfono)."
pb "Delete :NSMotionUsageDescription"; pb "Add :NSMotionUsageDescription string Serve per guardarti intorno nel rave ruotando il telefono."
pb "Delete :ITSAppUsesNonExemptEncryption"; pb "Add :ITSAppUsesNonExemptEncryption bool false"
pb "Delete :UIStatusBarHidden"; pb "Add :UIStatusBarHidden bool true"
# lo schermo degli occhiali come scena separata
pb "Add :UIApplicationSceneManifest:UISceneConfigurations dict"
pb "Delete :UIApplicationSceneManifest:UISceneConfigurations:UIWindowSceneSessionRoleExternalDisplayNonInteractive"
pb "Add :UIApplicationSceneManifest:UISceneConfigurations:UIWindowSceneSessionRoleExternalDisplayNonInteractive array"
pb "Add :UIApplicationSceneManifest:UISceneConfigurations:UIWindowSceneSessionRoleExternalDisplayNonInteractive:0 dict"
pb "Add :UIApplicationSceneManifest:UISceneConfigurations:UIWindowSceneSessionRoleExternalDisplayNonInteractive:0:UISceneConfigurationName string Glasses"
pb "Add :UIApplicationSceneManifest:UISceneConfigurations:UIWindowSceneSessionRoleExternalDisplayNonInteractive:0:UISceneDelegateClassName string \$(PRODUCT_MODULE_NAME).GlassesSceneDelegate"
/usr/libexec/PlistBuddy -c "Print" "$P"
# icona 1024×1024 senza trasparenza
ICON=$(ls "$APP"/Assets.xcassets/AppIcon.appiconset/*.png | head -1)
cp icon-1024.png "$ICON"
