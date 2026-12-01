/**
 * Google Apps Script: nhận RSVP và lời chúc từ trang cưới, ghi vào Google Sheets.
 * Dán vào Extensions > Apps Script của một Google Sheet, rồi Deploy > Web app.
 */
var SHEET_RSVP = 'RSVP';
var SHEET_WISHES = 'LoiChuc';
var HEAD = {
  RSVP: ['Thời gian', 'Tên', 'Tham dự', 'Số khách', 'Bên', 'Ăn uống', 'Lời nhắn'],
  LoiChuc: ['Thời gian', 'Tên', 'Lời chúc']
};

function sheet_(name) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(name);
  if (!sh) { sh = ss.insertSheet(name); sh.appendRow(HEAD[name]); }
  return sh;
}

function out_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

// Chặn công thức (=, +, -, @) khi mở trong Sheets
function clean_(v, max) {
  var s = String(v == null ? '' : v).trim().substring(0, max);
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);
    var d = JSON.parse(e.postData.contents);
    if (d.website) return out_({ ok: true }); // honeypot
    var name = clean_(d.name, 60);
    if (!name) return out_({ ok: false, error: 'name' });
    var now = new Date();
    if (d.type === 'rsvp') {
      var guests = Number(d.guests) || 1;
      if (['yes', 'no'].indexOf(d.attending) < 0 || guests < 1 || guests > 10) return out_({ ok: false, error: 'fields' });
      sheet_(SHEET_RSVP).appendRow([now, name, d.attending, guests, clean_(d.side, 10), clean_(d.diet, 200), clean_(d.message, 500)]);
      return out_({ ok: true });
    }
    if (d.type === 'wish') {
      var msg = clean_(d.message, 400);
      if (!msg) return out_({ ok: false, error: 'message' });
      sheet_(SHEET_WISHES).appendRow([now, name, msg]);
      return out_({ ok: true });
    }
    return out_({ ok: false, error: 'type' });
  } catch (err) {
    return out_({ ok: false, error: 'invalid' });
  } finally {
    lock.releaseLock();
  }
}

// GET ?action=wishes -> 100 lời chúc mới nhất (chỉ tên + lời chúc, không lộ RSVP)
function doGet(e) {
  if (!e || !e.parameter || e.parameter.action !== 'wishes') return out_({ ok: true });
  var sh = sheet_(SHEET_WISHES), n = sh.getLastRow() - 1;
  if (n < 1) return out_([]);
  var rows = sh.getRange(2, 1, n, 3).getValues().reverse().slice(0, 100);
  return out_(rows.map(function (r) { return { name: r[1], message: r[2] }; }));
}
