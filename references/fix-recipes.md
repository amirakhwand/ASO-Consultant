# Fix Recipes: Changes claude-aso Can Make in the Repo

Every recipe here is something the skill can apply directly (with the user's go-ahead for anything outside store-metadata files). Adapt the names and thresholds to the codebase. Don't paste them in blindly. Every change must compile and follow the project's existing patterns.

---
## 1. Store metadata as code (fastlane / EAS)
If the repo has no metadata files, scaffold them so listing text is versioned, reviewed and linted.

**iOS (fastlane deliver):** `fastlane/metadata/<locale>/`
```
name.txt  subtitle.txt  keywords.txt  promotional_text.txt  description.txt  release_notes.txt
marketing_url.txt  support_url.txt  privacy_url.txt
```
Root files: `primary_category.txt`, `secondary_category.txt`, `copyright.txt`. `fastlane/metadata/default/` gives fallbacks for all locales. Screenshots go in `fastlane/screenshots/<locale>/`.
- Pull current values: `fastlane deliver download_metadata` (and `download_screenshots`).
- Push: `fastlane deliver --skip_binary_upload --skip_screenshots`. **Human decision.**

**Android (fastlane supply):** `fastlane/metadata/android/<locale>/`
```
title.txt  short_description.txt  full_description.txt  video.txt  changelogs/<versionCode>.txt
images/icon.png  images/featureGraphic.png  images/phoneScreenshots/*.png  images/tenInchScreenshots/ ...
```
- Pull: `fastlane supply init`. Push: `fastlane supply --skip_upload_apk --skip_upload_aab`. **Human decision.**

**Expo:** `store.config.json` with `eas metadata:pull` / `eas metadata:push` (Apple only).

Write files with `scripts/metadata_apply.py --proposal proposal.json --target fastlane/metadata`. It refuses to write if lint finds critical issues.

A CI lint step is optional. Add it only if the user wants it:
```yaml
# .github/workflows/aso-lint.yml
name: ASO lint
on: [pull_request]
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 path/to/claude-aso/scripts/metadata_lint.py fastlane/metadata
```

---
## 2. In-app review prompt (success-moment trigger)

### Swift / SwiftUI (iOS 15+; StoreKit 2 API on iOS 16+)
Check the deployment target first (`IPHONEOS_DEPLOYMENT_TARGET`, or `minimum_os_version` in the lookup). `AppStore.requestReview(in:)` and `@Environment(\.requestReview)` need iOS 16; below that, fall back to `SKStoreReviewController.requestReview(in:)`.
```swift
import StoreKit
import SwiftUI
import UIKit

/// Decides whether this is a good moment to ask. Count successes where they happen; ask after the UI settles.
@MainActor
final class ReviewPromptPolicy {
    static let shared = ReviewPromptPolicy()
    private let d = UserDefaults.standard
    private let minSessions = 3, minDaysSinceInstall = 2, minSuccessEvents = 3
    private let cooldownDays = 60.0

    func recordSession() { d.set(d.integer(forKey: "rp.sessions") + 1, forKey: "rp.sessions")
        if d.object(forKey: "rp.installDate") == nil { d.set(Date(), forKey: "rp.installDate") } }
    func recordSuccess() { d.set(d.integer(forKey: "rp.successes") + 1, forKey: "rp.successes") }
    func recordProblem() { d.set(Date(), forKey: "rp.lastProblem") } // crash/error/paywall decline

    var shouldAsk: Bool {
        let version = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? ""
        guard d.string(forKey: "rp.lastVersionAsked") != version else { return false }
        guard d.integer(forKey: "rp.sessions") >= minSessions,
              d.integer(forKey: "rp.successes") >= minSuccessEvents,
              let install = d.object(forKey: "rp.installDate") as? Date,
              Date().timeIntervalSince(install) > minDaysSinceInstall * 86_400 else { return false }
        if let last = d.object(forKey: "rp.lastAsked") as? Date,
           Date().timeIntervalSince(last) < cooldownDays * 86_400 { return false }
        if let p = d.object(forKey: "rp.lastProblem") as? Date, Date().timeIntervalSince(p) < 86_400 { return false }
        return true
    }
    func markAsked() {
        d.set(Date(), forKey: "rp.lastAsked")
        d.set(Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String, forKey: "rp.lastVersionAsked")
    }

    /// Asks the system (which decides whether to show anything) if the policy allows it.
    func askIfAppropriate() {
        guard shouldAsk, let scene = UIApplication.shared.connectedScenes
            .first(where: { $0.activationState == .foregroundActive }) as? UIWindowScene else { return }
        if #available(iOS 16, *) {
            AppStore.requestReview(in: scene)
        } else {
            SKStoreReviewController.requestReview(in: scene)   // iOS 14-15 fallback
        }
        markAsked()
    }
}

// Count the success in the action that completes it (not in .task/.onAppear, which re-run on every appearance
// and double-count), then ask once the success UI has settled.
struct HabitRow: View {
    let habit: Habit
    @State private var justCompleted = false
    var body: some View {
        Button("Mark done") {
            habit.complete()
            ReviewPromptPolicy.shared.recordSuccess()
            justCompleted = true
        }
        .task(id: justCompleted) {                                 // iOS 15+
            guard justCompleted else { return }
            try? await Task.sleep(nanoseconds: 1_500_000_000)       // let the success UI settle
            ReviewPromptPolicy.shared.askIfAppropriate()
            justCompleted = false
        }
    }
}
```
- The button completes the user's task; it is not a "Rate us" button. The prompt comes from the policy after a delay, and only when every condition holds.
- Apps that target iOS 16+ only may use SwiftUI's `@Environment(\.requestReview)` instead of the scene lookup. Keep the same `shouldAsk` check and `markAsked()`, and still record successes in the action.
- UIKit: `if let scene = view.window?.windowScene { AppStore.requestReview(in: scene) }`.
- Replace any `SKStoreReviewController.requestReview()` call (the scene-less form is deprecated since iOS 14, the whole class since iOS 18). Keep `SKStoreReviewController.requestReview(in:)` only as the pre-iOS 16 fallback above.
- "Rate us" button in Settings:
  `openURL(URL(string: "https://apps.apple.com/app/id<APP_ID>?action=write-review")!)`

### Kotlin (Play In-App Review)
```kotlin
// build.gradle(.kts): implementation("com.google.android.play:review-ktx:2.0.2")
import com.google.android.play.core.review.ReviewManagerFactory

object ReviewPrompt {
    fun maybeAsk(activity: Activity, policy: ReviewPolicy) {
        if (!policy.shouldAsk()) return                      // engagement-based only, no sentiment question
        val manager = ReviewManagerFactory.create(activity)
        manager.requestReviewFlow().addOnCompleteListener { req ->
            if (req.isSuccessful) {
                manager.launchReviewFlow(activity, req.result).addOnCompleteListener { policy.markAsked() }
            }                                                // on failure: do nothing, never fall back to a custom dialog
        }
    }
}
// "Rate us" button → open the listing instead of the API:
fun openStoreListing(ctx: Context) {
    val pkg = ctx.packageName
    try { ctx.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=$pkg"))) }
    catch (e: ActivityNotFoundException) {
        ctx.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=$pkg")))
    }
}
```
`ReviewPolicy` uses the same signals as the Swift version (sessions, success count, days since install, cooldown, no recent problem), stored in DataStore or SharedPreferences.

### Flutter
```dart
// pubspec: in_app_review: ^2.0.9
final inAppReview = InAppReview.instance;
Future<void> maybeAskForReview() async {
  if (!await ReviewPolicy.shouldAsk()) return;
  if (await inAppReview.isAvailable()) {
    await inAppReview.requestReview();
    await ReviewPolicy.markAsked();
  }
}
// Settings "Rate us": inAppReview.openStoreListing(appStoreId: '<APP_ID>');
```

### React Native / Expo
```ts
// expo install expo-store-review
import * as StoreReview from 'expo-store-review';
export async function maybeAskForReview() {
  if (!(await reviewPolicy.shouldAsk())) return;
  if (await StoreReview.hasAction()) {
    await StoreReview.requestReview();
    await reviewPolicy.markAsked();
  }
}
// Settings "Rate us": Linking.openURL(StoreReview.storeUrl() ?? fallbackUrl)
```
For bare React Native: `react-native-in-app-review` (`InAppReview.RequestInAppReview()`).

**Remove any sentiment gate:** delete "Enjoying the app? Yes/No" dialogs that sit in front of the prompt. Move "No → send feedback" to a permanent Settings → "Send feedback" entry.

---
## 3. Deep links (needed for CPP/CSL deep links, web-to-app, sharing)
**iOS: Associated Domains**
- Entitlement: `com.apple.developer.associated-domains = ["applinks:example.com"]`
- `https://example.com/.well-known/apple-app-site-association`: no extension, HTTPS, no redirects.
```json
{ "applinks": { "details": [ { "appIDs": ["TEAMID.com.example.app"],
  "components": [ { "/": "/open/*" }, { "/": "/invite/*" } ] } ] } }
```

**Android: App Links**
```xml
<intent-filter android:autoVerify="true">
  <action android:name="android.intent.action.VIEW" />
  <category android:name="android.intent.category.DEFAULT" />
  <category android:name="android.intent.category.BROWSABLE" />
  <data android:scheme="https" android:host="example.com" android:pathPrefix="/open" />
</intent-filter>
```
`https://example.com/.well-known/assetlinks.json`:
```json
[{"relation":["delegate_permission/common.handle_all_urls"],
  "target":{"namespace":"android_app","package_name":"com.example.app",
  "sha256_cert_fingerprints":["<PLAY APP SIGNING SHA-256>"]}}]
```
Use the **Play App Signing** certificate fingerprint (Play Console → App integrity), not the upload key. Verify with:
`adb shell pm verify-app-links --re-verify com.example.app`

---
## 4. Website: Smart App Banner, structured data, store badges
Add to `<head>` on the landing page and key content pages:
```html
<meta name="apple-itunes-app" content="app-id=123456789, app-argument=https://example.com/open/home">
```
JSON-LD (only with real, visible ratings):
```html
<script type="application/ld+json">
{ "@context": "https://schema.org", "@type": "MobileApplication",
  "name": "Habitly: Habit Tracker", "operatingSystem": "iOS, Android",
  "applicationCategory": "HealthApplication",
  "offers": { "@type": "Offer", "price": "0", "priceCurrency": "USD" },
  "aggregateRating": { "@type": "AggregateRating", "ratingValue": "4.8", "ratingCount": "12500" },
  "downloadUrl": ["https://apps.apple.com/app/id123456789",
                  "https://play.google.com/store/apps/details?id=com.example.app"],
  "sameAs": ["https://apps.apple.com/app/id123456789",
             "https://play.google.com/store/apps/details?id=com.example.app"] }
</script>
```
- Use the official store badges, linking to the app's store URLs. On iOS, add a CPP `?ppid=` or campaign token (`?pt=…&ct=…`). On Play, add `&referrer=utm_source%3Dwebsite`.
- Landing page copy: one-line category descriptor ("Habitly is a habit tracker app for iPhone and Android"), features, use cases, pricing model, FAQ, platforms. AI assistants and web search read this. See `offstore-ai-discovery.md`.

---
## 5. Display name (on-device)
- iOS `CFBundleDisplayName` and Android `@string/app_name` should be **short (~12 chars)** so they don't truncate under the icon. Usually just the brand.
- Keywords belong in the store title, not the home-screen label.

---
## 6. Android size & quality
```kotlin
android {
  buildTypes { release { isMinifyEnabled = true; isShrinkResources = true
      proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro") } }
  defaultConfig { targetSdk = 36 }   // required since Aug 31, 2026; 37 from Aug 2027
}
```
- Ship an App Bundle (`bundleRelease`). Use Play Asset Delivery for large assets.
- R8 also covers Google's Feb 2027 DEX-optimization threshold (≥25% for apps with >10 MB DEX).
- Large screens: don't lock `screenOrientation`, and don't set `resizeableActivity="false"`. Tier 3 adaptive quality is required from April 2027.

---
## 7. Localization scaffolding
- Add a localized metadata folder per target locale. Fill it with **locale-specific keyword research**, not literal translation.
- iOS: add the overflow keyword locale only in a slot the app does not serve as a real listing (check with `store_fetch.py ios-locales`; e.g. `vi/keywords.txt` for the US storefront when there is no Vietnamese listing or UI). Never put English overflow into a live es-MX listing. See `localization.md` (decision table).
- Add app UI string catalogs (`Localizable.xcstrings`, `values-xx/strings.xml`) only if the user asks. That's a product decision.

---
## 8. Release notes
Replace generic notes with a benefit-first template:
```
New: <feature> — <what the user can now do>.
Improved: <change> — <why it matters>.
Fixed: <issue users reported> (thanks for the reviews!).
```
