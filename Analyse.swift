import Foundation
import Vision
import ImageIO

for name in CommandLine.arguments.dropFirst() {
    var words = [String]()
    var movement = [Double]()
    let request = VNRecognizeTextRequest()
    request.recognitionLanguages = ["zh-Hans","en-US"]
    request.usesLanguageCorrection = false
    request.minimumTextHeight = 0.018
    let face = VNDetectFaceLandmarksRequest()
    let handler = VNImageRequestHandler(url: URL(fileURLWithPath:name))
    do {
        try? handler.perform([face])
        try? handler.perform([request])
        for item in request.results ?? [] {
            guard let text = item.topCandidates(1).first?.string else {continue}
            let value = text.filter { $0 >= "一" && $0 <= "鿿" }
            if value.count >= 2 {words.append(value)}
        }
        if let landmarks = face.results?.max(by: {$0.boundingBox.width < $1.boundingBox.width})?.landmarks {
            for region in [landmarks.innerLips,landmarks.leftEye,landmarks.rightEye,landmarks.leftEyebrow] {
                let pts = region?.normalizedPoints.map{Double($0.y)} ?? []
                movement.append((pts.max() ?? 0) - (pts.min() ?? 0))
            }
        }
    } catch {fputs("\(error)\n",stderr)}
    let text = words.max(by: {$0.count < $1.count}) ?? ""
    let pinyin = text.applyingTransform(.mandarinToLatin,reverse:false) ?? ""
    let row:[String:Any] = ["text":text,"pinyin":pinyin,"face":movement]
    print(String(data:try JSONSerialization.data(withJSONObject:row),encoding:.utf8)!)
}
if CommandLine.arguments.count == 1 {
    while let line = readLine() {
        print(line.applyingTransform(.mandarinToLatin,reverse:false) ?? "")
    }
}
