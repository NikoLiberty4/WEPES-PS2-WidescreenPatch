import CoreGraphics
let l = CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as! [[String:Any]]
var best = 0; var area = 0.0
for w in l where (w["kCGWindowOwnerName"] as? String) == "ARMSX2" {
  let b = w["kCGWindowBounds"] as! [String:Double]; let a = b["Width"]! * b["Height"]!
  if a > area { area = a; best = w["kCGWindowNumber"] as! Int }
}
print(best)
