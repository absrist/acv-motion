import Foundation
import CoreText
import CoreGraphics
// the outlines of words in their own scripts, shaped by macOS itself (Indian scripts need real shaping), as straight-line loops for Blender
struct W: Codable { let key: String; let text: String; let font: String; let used: String; let w: Double; let loops: [[[Double]]]; let gi: [Int] }
let list: [(String, String, String)] = [
 ("Kannada","ಕನ್ನಡ","KannadaSangamMN-Bold"),("Tamil","தமிழ்","TamilSangamMN-Bold"),("Telugu","తెలుగు","TeluguSangamMN-Bold"),("Urdu","اردو","NotoNastaliqUrdu-Bold"),("Hindi","हिन्दी","KohinoorDevanagari-Semibold"),("Malayalam","മലയാളം","MalayalamSangamMN-Bold"),
 ("Marathi","मराठी","KohinoorDevanagari-Semibold"),("Bengali","বাংলা","KohinoorBangla-Semibold"),("Gujarati","ગુજરાતી","KohinoorGujarati-Bold"),("Odia","ଓଡ଼ିଆ","OriyaSangamMN-Bold"),("Punjabi","ਪੰਜਾਬੀ","GurmukhiSangamMN-Bold"),("Assamese","অসমীয়া","KohinoorBangla-Semibold"),
 ("Nepali","नेपाली","KohinoorDevanagari-Semibold"),("Konkani","कोंकणी","KohinoorDevanagari-Semibold"),("Sindhi","سنڌي","GeezaPro-Bold"),("Kashmiri","کٲشُر","NotoNastaliqUrdu-Bold"),("Maithili","मैथिली","KohinoorDevanagari-Semibold"),("Sanskrit","संस्कृतम्","KohinoorDevanagari-Semibold"),
 ("Santali","ᱥᱟᱱᱛᱟᱲᱤ","NotoSansOlChiki-Regular"),("Manipuri","ꯃꯤꯇꯩꯂꯣꯟ","NotoSansMeeteiMayek-Regular"),("Dogri","डोगरी","KohinoorDevanagari-Semibold"),("Bodo","बर'","KohinoorDevanagari-Semibold"),("Tulu","ತುಳು","KannadaSangamMN-Bold"),("Kodava","ಕೊಡವ","KannadaSangamMN-Bold"),("English","English","AvenirNext-Bold")]
// other words: swift lang_glyphs.swift <out.json> <in.json>, in.json = [[key, text, font], ...]
let extra: [[String]] = CommandLine.arguments.count > 2 ? try! JSONDecoder().decode([[String]].self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[2]))) : []
var out: [W] = []
for (k, t, fn) in (extra.isEmpty ? list : extra.map { ($0[0], $0[1], $0[2]) }) {
  let f = CTFontCreateWithName(fn as CFString, 100, nil); let a = NSAttributedString(string: t, attributes: [NSAttributedString.Key(kCTFontAttributeName as String): f]); let line = CTLineCreateWithAttributedString(a)
  var loops: [[[Double]]] = []; var gi: [Int] = []; var gn = 0; var used = Set<String>()
  for r in CTLineGetGlyphRuns(line) as! [CTRun] {
    let n = CTRunGetGlyphCount(r); var g = [CGGlyph](repeating: 0, count: n), p = [CGPoint](repeating: .zero, count: n); CTRunGetGlyphs(r, CFRangeMake(0, 0), &g); CTRunGetPositions(r, CFRangeMake(0, 0), &p)
    let at = CTRunGetAttributes(r) as NSDictionary; let rf = at[kCTFontAttributeName as String] as! CTFont; used.insert(CTFontCopyPostScriptName(rf) as String)
    for i in 0..<n {
      guard let path = CTFontCreatePathForGlyph(rf, g[i], nil) else { continue }
      var cur: [[Double]] = []; var last = CGPoint.zero; let o = p[i]
      func add(_ q: CGPoint) { cur.append([Double(q.x + o.x) / 100, Double(q.y + o.y) / 100]); last = q }
      path.applyWithBlock { e in let el = e.pointee; let P = el.points
        switch el.type {
        case .moveToPoint: if cur.count > 2 { loops.append(cur) }; cur = []; add(P[0])
        case .addLineToPoint: add(P[0])
        case .addQuadCurveToPoint: let s = last, c = P[0], d = P[1]; for j in 1...6 { let u = CGFloat(j) / 6, v = 1 - u; add(CGPoint(x: v*v*s.x + 2*v*u*c.x + u*u*d.x, y: v*v*s.y + 2*v*u*c.y + u*u*d.y)) }
        case .addCurveToPoint: let s = last, c = P[0], c2 = P[1], d = P[2]; for j in 1...8 { let u = CGFloat(j) / 8, v = 1 - u; let x = v*v*v*s.x + 3*v*v*u*c.x + 3*v*u*u*c2.x + u*u*u*d.x, y = v*v*v*s.y + 3*v*v*u*c.y + 3*v*u*u*c2.y + u*u*u*d.y; add(CGPoint(x: x, y: y)) }
        case .closeSubpath: if cur.count > 2 { loops.append(cur) }; cur = []
        @unknown default: break } }
      if cur.count > 2 { loops.append(cur) }
      while gi.count < loops.count { gi.append(gn) }; gn += 1
    }
  }
  out.append(W(key: k, text: t, font: fn, used: used.sorted().joined(separator: ","), w: CTLineGetTypographicBounds(line, nil, nil, nil) / 100, loops: loops, gi: gi)); print(k, used.sorted(), loops.count)
}
let enc = JSONEncoder(); try! enc.encode(out).write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
