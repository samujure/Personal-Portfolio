/* Picks the landscape behind the page. Every two days it moves to the next frame in the list,
   at local midnight, and everyone sees the same one on a given day. The frames are hand-picked
   seeds of {Shan, Shui}*, made by tools/shanshui.py into img/shanshui/.
   Add ?landscape=SEED to any page to preview one. Without JavaScript the CSS shows seed 2718. */
(function () {
  var seeds = [2718, 12437, 31644, 54910, 42545, 76487, 52093, 9594, 6599, 7847, 85419, 5014, 76514, 29360];
  var DAYS_PER_FRAME = 2;

  var localDay = Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);
  var seed = seeds[Math.floor(localDay / DAYS_PER_FRAME) % seeds.length];

  var asked = /[?&]landscape=(\d+)/.exec(location.search);
  if (asked && seeds.indexOf(+asked[1]) !== -1) seed = +asked[1];

  // resolve from this script's own address, so pages in sub-folders (notes, essays) work too
  var here = (document.currentScript && document.currentScript.src) || document.baseURI;
  var url = new URL('../img/shanshui/' + seed + '.webp', here).href;
  document.documentElement.style.setProperty('--landscape', 'url("' + url + '")');
})();
