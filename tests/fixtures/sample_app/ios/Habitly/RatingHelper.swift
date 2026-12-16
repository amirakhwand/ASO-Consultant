import StoreKit
import UIKit

final class RatingHelper {
    func askIfHappy(from vc: UIViewController) {
        let alert = UIAlertController(title: "Enjoying Habitly?", message: nil, preferredStyle: .alert)
        alert.addAction(UIAlertAction(title: "Yes!", style: .default) { _ in
            SKStoreReviewController.requestReview()
        })
        alert.addAction(UIAlertAction(title: "Not really", style: .cancel))
        vc.present(alert, animated: true)
    }
}
