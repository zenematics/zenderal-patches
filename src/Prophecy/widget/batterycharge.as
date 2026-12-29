// Zenderal - Prophecy: the Gadgets Battery Charge gauge. Interface/exported/widgets/zenderal/batterycharge.swf, frame 1.
//
// A SkyUI HUD widget (our own code; no SkyUI code is copied), the Arcane Fever Gauge's sibling: same body, frame ring
// and diamond tips in Vel'dun's bar colours, so the two read as one set. SkyUI's widget loader loads this movie into
// _root.WidgetContainer.<id> and talks to the clip named "widget" through the functions below. The Papyrus side is
// ZP_GadgetBattery (extends SKI_WidgetBase); it sends the charge and state (setCharge), whether a Gadgets power is
// learned (setWanted) and the layout (setLayout).
//
// Built by src/Prophecy/tools/11-build-battery-widget.py (skeleton SWF + FFDec's AS2 compiler).
// Never edit the .swf: edit this file and rebuild.
//
// Look: a dark disc, a thin ring in the bar frame's colour (#7D7767) with diamond tips at the four points, and a
// charge arc in four cells of 25% (an Explosive Tripwire's cost is one cell) that fills clockwise from the top:
// steel cyan while charging; bright cyan and gently pulsing when full (every gadget needs a full battery). A gadget
// spends its cost at once and the arc eases down to what is left, then charges again (curator 2026-12-11: "the charge
// mechanic should start as soon as you use a skill"). In the middle a lightning bolt inside a cog, brass at rest, cyan
// when full. The arc flashes when the battery becomes full. (State 2, amber "draining", is from the first build, when a
// gadget drained the battery over its uptime; ZP_GadgetBattery no longer sends it.)
//
// Two hosts, one movie (W.host), exactly as the fever gauge:
// - "truehud": Papyrus loads a copy into TrueHUD's movie (menu "TrueHUD") next to TrueHUD's player widget in
//   _root.TrueHUD.TrueHUD_MainVisibilityWidgets (the list's visible bars). It measures those bars itself.
// - "hud": SkyUI's widget loader puts a copy in the HUD menu, following Vel'dun's own bar frames; Papyrus keeps it
//   hidden while the TrueHUD copy is placed.
// Where: always just right of the Arcane Fever gauge (curator, 2026-12-11). Its clip is found in the same host (the
// TrueHUD copy is ZFG_ArcaneFeverGauge beside ours, the HUD copy a SkyUI widget whose movie answers zfgReady) and read
// wherever it is placed, shown, faded or hidden; not found, its slot is worked out from the bars with the fever gauge's
// own layout numbers and the battery still sits right of it, never in it. (Standalone, e.g. tools/12-preview-battery-widget.py's page in Ruffle, the movie centres itself and
// cycles charging -> full -> a gadget's cost spent -> charging.)

var W = this.createEmptyMovieClip("widget", 1);
W.host = _root.HUDMovieBaseInstance != undefined ? "hud" : (_root.TrueHUD != undefined ? "truehud" : "preview");

// ---- constants ------------------------------------------------------------------------------------
W.R0 = 50;                   // drawing radius; the clip is scaled to the computed radius
W.C_BODY = 0x1D1A17;         // Vel'dun bar body (as the fever gauge)
W.C_BODY2 = 0x231F20;
W.C_FRAME = 0x7D7767;        // Vel'dun bar frame
W.C_GLYPH = 0xCFC3A6;        // symbol at rest (brass)
W.C_TRACK = 0x16303A;        // empty cell channel
W.C_ARC = 0x2FA9C4;          // charging
W.C_GLOW = 0x45C4DC;
W.C_EDGE = 0x9BEFFF;         // leading edge while charging
W.C_FULL = 0x5BE3F6;         // full
W.C_FULLGLOW = 0x8AF2FF;
W.C_DRAIN = 0xD8962E;        // draining (amber)
W.C_DRAINGLOW = 0xF0B44A;
W.C_DRAINEDGE = 0xFFE19A;
W.C_FLASH = 0xE9FDFF;        // flash on becoming full
W.R_ARC1 = 38.2;             // arc channel, inner radius
W.R_ARC2 = 45.4;             // arc channel, outer radius
W.CELLS = 4;
W.CELL_GAP = 0.075;          // radians left empty at each side of a cell boundary (where the diamonds sit)
W.LOW_FROM = 0;              // (unused) - the cells say enough

// Corners of Vel'dun's bar frame (shape 758) in the meter clips' own coordinates (the fever gauge's numbers).
W.HEALTH_TOP_RIGHT = {x: 142.69, y: -37.35};
W.MANA_BOTTOM_RIGHT = {x: 396.3, y: -24.5};

W.MODES = ["All", "Favor", "MovementDisabled", "Swimming", "WarHorseMode", "HorseMode", "InventoryMode", "BookMode", "DialogueMode", "StealthMode", "SleepWaitMode", "BarterMode", "TweenMode", "WorldMapMode", "JournalMode", "CartMode", "VATSPlayback"];

// ---- state ----------------------------------------------------------------------------------------
W.charge = 0;                // target value, 0-100
W.shown = -1;                // drawn value (eases toward charge); -1 = nothing received yet
W.state = 0;                 // 0 charging, 1 full, 2 draining
W.flashA = 0;
W.userAlpha = 100;
// radiusK / gapK are the fever gauge's own (Papyrus sends ZFG_ArcaneFeverWidget's RadiusK / GapK): both gauges share
// the radius, and gapK finds the fever gauge's slot when its clip is not found. pairGapK: tip to tip between the two,
// the same visible gap the fever gauge keeps from the bars ((0.15 - 0.051) x height).
W.layout = {radiusK: 0.64, gapK: 0.15, pairGapK: 0.10};
W.TIP_K = 1.08;              // both gauges' diamond tips reach 1.08 x the radius
W.posX = 1110;               // fallback position (1280x720 units), right of the fever gauge's fallback
W.posY = 660;
W.hudMetrics = undefined;
W.tick = 0;
W.lastT = undefined;
W.placed = "";
W.active = false;            // found the bars it follows (Papyrus reads this on the TrueHUD copy)
W.suppressed = false;        // Papyrus hides the HUD copy while the TrueHUD copy is active
W.wanted = false;            // a Gadgets power is learned (Papyrus)
W.zbgReady = true;           // Papyrus checks this to know the movie has loaded

// ---- drawing helpers (the fever gauge's) ----------------------------------------------------------
W.band = function(mc, r1, r2, a0, a1, col, al)
{
   var n = Math.max(2, Math.ceil(Math.abs(a1 - a0) / 0.05));
   var i;
   var a;
   mc.beginFill(col, al);
   mc.moveTo(r2 * Math.cos(a0), r2 * Math.sin(a0));
   for (i = 1; i <= n; i++)
   {
      a = a0 + (a1 - a0) * i / n;
      mc.lineTo(r2 * Math.cos(a), r2 * Math.sin(a));
   }
   for (i = n; i >= 0; i--)
   {
      a = a0 + (a1 - a0) * i / n;
      mc.lineTo(r1 * Math.cos(a), r1 * Math.sin(a));
   }
   mc.endFill();
};

W.disc = function(mc, r, col, al)
{
   var i;
   var a;
   mc.beginFill(col, al);
   mc.moveTo(r, 0);
   for (i = 1; i <= 96; i++)
   {
      a = i * 2 * Math.PI / 96;
      mc.lineTo(r * Math.cos(a), r * Math.sin(a));
   }
   mc.endFill();
};

W.diamond = function(mc, a, rc, hl, hw, col, al)
{
   var c = Math.cos(a);
   var s = Math.sin(a);
   mc.beginFill(col, al);
   mc.moveTo((rc + hl) * c, (rc + hl) * s);
   mc.lineTo(rc * c - hw * s, rc * s + hw * c);
   mc.lineTo((rc - hl) * c, (rc - hl) * s);
   mc.lineTo(rc * c + hw * s, rc * s - hw * c);
   mc.lineTo((rc + hl) * c, (rc + hl) * s);
   mc.endFill();
};

// Rounded rectangle outline (current line style), corners of radius rr.
W.roundRect = function(g, x0, y0, x1, y1, rr)
{
   g.moveTo(x0 + rr, y0);
   g.lineTo(x1 - rr, y0);
   g.curveTo(x1, y0, x1, y0 + rr);
   g.lineTo(x1, y1 - rr);
   g.curveTo(x1, y1, x1 - rr, y1);
   g.lineTo(x0 + rr, y1);
   g.curveTo(x0, y1, x0, y1 - rr);
   g.lineTo(x0, y0 + rr);
   g.curveTo(x0, y0, x0 + rr, y0);
};

// The symbol (curator 2026-12-11: "a lightning bolt inside a Cog"; a battery until then): an eight-tooth cog, a
// ring with a round hollow (the second sub-path cuts it: the drawing API fills even-odd), and a lightning bolt in the
// hollow, point-symmetric about the centre and clear of the ring.
W.COG = {teeth: 8, tip: 27.5, root: 23.0, hole: 16.0, baseHalf: 0.22, tipHalf: 0.14};
W.drawGlyph = function(g, col)
{
   var k = this.COG;
   var step = 2 * Math.PI / k.teeth;
   var i;
   var j;
   var a;
   var t;
   g.clear();
   g.lineStyle();
   g.beginFill(col, 100);
   g.moveTo(k.root * Math.cos(-k.baseHalf), k.root * Math.sin(-k.baseHalf));
   for (i = 0; i < k.teeth; i++)
   {
      a = i * step;
      g.lineTo(k.tip * Math.cos(a - k.tipHalf), k.tip * Math.sin(a - k.tipHalf));
      g.lineTo(k.tip * Math.cos(a + k.tipHalf), k.tip * Math.sin(a + k.tipHalf));
      g.lineTo(k.root * Math.cos(a + k.baseHalf), k.root * Math.sin(a + k.baseHalf));
      for (j = 1; j <= 4; j++)
      {
         t = a + k.baseHalf + (step - 2 * k.baseHalf) * j / 4;
         g.lineTo(k.root * Math.cos(t), k.root * Math.sin(t));
      }
   }
   g.moveTo(k.hole, 0);
   for (i = 1; i <= 48; i++)
   {
      a = i * 2 * Math.PI / 48;
      g.lineTo(k.hole * Math.cos(a), k.hole * Math.sin(a));
   }
   g.endFill();
   g.beginFill(col, 100);
   g.moveTo(3.2, -13.0);
   g.lineTo(-6.2, 1.6);
   g.lineTo(-0.8, 1.6);
   g.lineTo(-3.2, 13.0);
   g.lineTo(6.2, -1.6);
   g.lineTo(0.8, -1.6);
   g.lineTo(3.2, -13.0);
   g.endFill();
};

W.build = function()
{
   var TWO_PI = 2 * Math.PI;
   var i;
   var a;
   this.bg = this.createEmptyMovieClip("bg", 1);
   this.disc(this.bg, 49.4, this.C_BODY, 60);
   this.disc(this.bg, 36.6, this.C_BODY2, 35);
   this.track = this.createEmptyMovieClip("track", 2);
   for (i = 0; i < this.CELLS; i++)
   {
      var c0 = -Math.PI / 2 + i * TWO_PI / this.CELLS;
      this.band(this.track, this.R_ARC1, this.R_ARC2, c0 + this.CELL_GAP, c0 + TWO_PI / this.CELLS - this.CELL_GAP, this.C_TRACK, 55);
   }
   this.arc = this.createEmptyMovieClip("arc", 3);
   this.flash = this.createEmptyMovieClip("flash", 4);
   this.flash._alpha = 0;
   this.ring = this.createEmptyMovieClip("ring", 5);
   this.band(this.ring, 47.2, 49.6, 0, TWO_PI, this.C_FRAME, 100);
   this.band(this.ring, 35.6, 36.6, 0, TWO_PI, this.C_FRAME, 70);
   for (i = 0; i < 4; i++)
   {
      a = i * Math.PI / 2;
      this.diamond(this.ring, a, 48.4, 5.6, 3.6, this.C_FRAME, 100);
      this.diamond(this.ring, a, 48.4, 2.6, 1.6, this.C_BODY, 100);
   }
   this.glyph = this.createEmptyMovieClip("glyph", 6);
   this.drawGlyph(this.glyph, this.C_GLYPH);
   this.glyph._xscale = this.glyph._yscale = 92;
   this.full = this.createEmptyMovieClip("full", 7);
   this.drawGlyph(this.full, this.C_FULLGLOW);
   this.full._xscale = this.full._yscale = 92;
   this.full._alpha = 0;
   this.drain = this.createEmptyMovieClip("drain", 8);
   this.drawGlyph(this.drain, this.C_DRAINGLOW);
   this.drain._xscale = this.drain._yscale = 92;
   this.drain._alpha = 0;
};

// The arc, cell by cell up to the drawn charge; colours by state.
W.drawArc = function()
{
   var TWO_PI = 2 * Math.PI;
   var p = Math.max(0, Math.min(100, this.shown)) / 100;
   var top = -Math.PI / 2;
   var end = top + p * TWO_PI;
   var col = this.state == 2 ? this.C_DRAIN : (this.state == 1 ? this.C_FULL : this.C_ARC);
   var glow = this.state == 2 ? this.C_DRAINGLOW : (this.state == 1 ? this.C_FULLGLOW : this.C_GLOW);
   var edge = this.state == 2 ? this.C_DRAINEDGE : this.C_EDGE;
   var i;
   this.arc.clear();
   this.flash.clear();
   if (p <= 0.002)
   {
      return;
   }
   var lastA1 = undefined;
   for (i = 0; i < this.CELLS; i++)
   {
      var c0 = top + i * TWO_PI / this.CELLS + this.CELL_GAP;
      var c1 = top + (i + 1) * TWO_PI / this.CELLS - this.CELL_GAP;
      if (end <= c0)
      {
         break;
      }
      var a1 = Math.min(end, c1);
      this.band(this.arc, this.R_ARC1 - 1.2, this.R_ARC2 + 1.2, c0, a1, glow, this.state == 1 ? 35 : 22);
      this.band(this.arc, this.R_ARC1, this.R_ARC2, c0, a1, col, 100);
      this.band(this.flash, this.R_ARC1, this.R_ARC2, c0, a1, this.C_FLASH, 100);
      lastA1 = a1;
      if (end < c1)
      {
         break;
      }
   }
   if (lastA1 != undefined && this.state != 1)
   {
      this.band(this.arc, this.R_ARC1, this.R_ARC2, Math.max(lastA1 - 0.08, top), lastA1, edge, 100);
   }
};

// ---- placement ------------------------------------------------------------------------------------
W.unite = function(box, b)
{
   if (b == undefined || isNaN(b.xMin) || isNaN(b.yMin) || b.xMax < b.xMin)
   {
      return box;
   }
   if (box == undefined)
   {
      return {xMin: b.xMin, xMax: b.xMax, yMin: b.yMin, yMax: b.yMax};
   }
   box.xMin = Math.min(box.xMin, b.xMin);
   box.xMax = Math.max(box.xMax, b.xMax);
   box.yMin = Math.min(box.yMin, b.yMin);
   box.yMax = Math.max(box.yMax, b.yMax);
   return box;
};

// TrueHUD's player widget: the box of the bars as you see them (the fever gauge's measurement, FRAME_PAD and all).
W.FRAME_PAD = 9.5;
W.measureTrueHUD = function()
{
   var pw = _root.TrueHUD.playerWidget;
   if (pw == undefined)
   {
      return undefined;
   }
   var holder = this._parent;
   var names = ["Health", "Magicka", "Stamina"];
   var box = undefined;
   var i;
   var k;
   for (i = 0; i < names.length; i++)
   {
      var bar = pw[names[i]];
      if (bar == undefined)
      {
         continue;
      }
      if (bar.Frame != undefined)
      {
         var fb = bar.Frame.getBounds(bar);
         var pts = [{x: fb.xMin + this.FRAME_PAD, y: fb.yMin}, {x: fb.xMax - this.FRAME_PAD, y: fb.yMin},
                    {x: fb.xMin + this.FRAME_PAD, y: fb.yMax}, {x: fb.xMax - this.FRAME_PAD, y: fb.yMax}];
         for (k = 0; k < pts.length; k++)
         {
            bar.localToGlobal(pts[k]);
            holder.globalToLocal(pts[k]);
            box = this.unite(box, {xMin: pts[k].x, xMax: pts[k].x, yMin: pts[k].y, yMax: pts[k].y});
         }
      }
      else
      {
         box = this.unite(box, bar.getBounds(holder));
      }
   }
   return box;
};

W.measureHUD = function()
{
   var hud = _root.HUDMovieBaseInstance;
   var hm = hud.Health.HealthMeter_mc;
   var mm = hud.Magica.MagickaMeter_mc;
   if (hm == undefined || mm == undefined)
   {
      return undefined;
   }
   var holder = this._parent;
   var a = {x: this.HEALTH_TOP_RIGHT.x, y: this.HEALTH_TOP_RIGHT.y};
   var b = {x: this.MANA_BOTTOM_RIGHT.x, y: this.MANA_BOTTOM_RIGHT.y};
   hm.localToGlobal(a);
   mm.localToGlobal(b);
   holder.globalToLocal(a);
   holder.globalToLocal(b);
   return {xMin: Math.min(a.x, b.x), xMax: Math.max(a.x, b.x), yMin: a.y, yMax: b.y};
};

// The Arcane Fever gauge's widget clip in the same host, if it is showing.
W.findFever = function()
{
   var fw = undefined;
   var host = this._parent._parent;
   if (this.host == "truehud")
   {
      fw = host.ZFG_ArcaneFeverGauge.widget;
   }
   else
   {
      var k;
      for (k in host)
      {
         var c = host[k];
         if (c != this._parent && c.widget != undefined && c.widget.zfgReady == true)
         {
            fw = c.widget;
         }
      }
   }
   // placed is enough: faded, hidden with its hotkey or suppressed, the slot is still the fever gauge's
   if (fw == undefined || fw.active != true || isNaN(fw._xscale) || fw._xscale <= 0 || isNaN(fw.R0))
   {
      return undefined;
   }
   return fw;
};

W.place = function()
{
   var box = this.host == "truehud" ? this.measureTrueHUD() : this.measureHUD();
   var r;
   var cx;
   var cy;
   var how = this.host;
   if (box != undefined && box.yMax - box.yMin > 2)
   {
      var h = box.yMax - box.yMin;
      r = h * this.layout.radiusK;
      // the fever gauge's slot: where its clip is, else where it would be
      var fr = r;
      var fx = box.xMax + h * this.layout.gapK + fr;
      var fy = (box.yMin + box.yMax) / 2;
      var fw = this.findFever();
      if (fw != undefined)
      {
         var pt = {x: fw._x, y: fw._y};
         fw._parent.localToGlobal(pt);
         this._parent.globalToLocal(pt);
         fr = fw._xscale / 100 * fw.R0;
         fx = pt.x;
         fy = pt.y;
         how = how + " beside the fever gauge";
      }
      else
      {
         how = how + " beside the fever gauge's slot";
      }
      // just right of it: its right tip, the gap, our left tip
      cx = fx + this.TIP_K * fr + h * this.layout.pairGapK + this.TIP_K * r;
      cy = fy;
      this.active = true;
   }
   else if (this.host == "hud")
   {
      var m = this.hudMetrics;
      r = 30;
      cx = this.posX;
      cy = this.posY;
      if (m != undefined)
      {
         cx = - m.hMin + (m.hMax + m.hMin) * this.posX / 1280;
         cy = - m.vMin + (m.vMax + m.vMin) * this.posY / 720;
      }
      how = "hud fallback, no Vel'dun bars";
      this.active = true;
   }
   else
   {
      this.active = false;
      how = "truehud, no player widget";
   }
   if (r != undefined)
   {
      this._x = cx;
      this._y = cy;
      this._xscale = this._yscale = 100 * r / this.R0;
   }
   var s = how + (r == undefined ? "" : " at " + Math.round(cx) + "," + Math.round(cy) + " r" + Math.round(r * 10) / 10);
   if (s != this.placed)
   {
      this.placed = s;
      if (_global.skse != undefined)
      {
         skse.Log("Zenderal Prophecy Battery Gauge: " + s);
      }
   }
};

// Show and fade with the bars it follows; only once a Gadgets power is learned.
W.follow = function()
{
   var v = this.active && !this.suppressed && this.wanted;
   var al = 100;
   var hb;
   var mb;
   if (this.host == "truehud")
   {
      var pw = _root.TrueHUD.playerWidget;
      if (pw == undefined || pw._visible == false)
      {
         v = false;
      }
      else
      {
         al = pw._alpha;
         var top = 0;
         var names = ["Health", "Magicka", "Stamina"];
         var i;
         for (i = 0; i < names.length; i++)
         {
            if (pw[names[i]] != undefined && pw[names[i]]._visible != false)
            {
               top = Math.max(top, pw[names[i]]._alpha);
            }
         }
         al = al * top / 100;
      }
   }
   else
   {
      var hud = _root.HUDMovieBaseInstance;
      if (hud != undefined)
      {
         if (hud._visible == false)
         {
            v = false;
         }
         if (hud._alpha != undefined)
         {
            al = hud._alpha;
         }
         hb = hud.Health;
         mb = hud.Magica;
         if (hb != undefined && mb != undefined)
         {
            if (hb._visible == false && mb._visible == false)
            {
               v = false;
            }
            if (hb.HealthMeter_mc != undefined && mb.MagickaMeter_mc != undefined)
            {
               al = al * Math.max(hb._alpha * hb.HealthMeter_mc._alpha, mb._alpha * mb.MagickaMeter_mc._alpha) / 10000;
            }
         }
      }
   }
   this._visible = v;
   this._alpha = al * this.userAlpha / 100;
};

W.onEnterFrame = function()
{
   var t = getTimer();
   var dt = this.lastT == undefined ? 0.016 : Math.min(0.1, (t - this.lastT) / 1000);
   this.lastT = t;
   if (this.tick % 20 == 0)
   {
      this.place();
   }
   this.tick++;
   this.follow();
   if (this.shown < 0)
   {
      return;
   }
   var d = this.charge - this.shown;
   if (Math.abs(d) > 0.05)
   {
      this.shown += d * Math.min(1, dt * 8);
      this.drawArc();
   }
   else if (this.shown != this.charge)
   {
      this.shown = this.charge;
      this.drawArc();
   }
   if (this.flashA > 0)
   {
      this.flashA = Math.max(0, this.flashA - dt * 90);
      this.flash._alpha = this.flashA;
   }
   var pulse = Math.sin(t / 1000 * Math.PI * 1.2);
   if (this.state == 1)
   {
      this.arc._alpha = 86 + 14 * pulse;
      this.full._alpha = 78 + 22 * pulse;
      this.drain._alpha = 0;
   }
   else if (this.state == 2)
   {
      this.arc._alpha = 100;
      this.full._alpha = 0;
      this.drain._alpha = 70 + 20 * Math.sin(t / 1000 * Math.PI * 2.4);
   }
   else
   {
      this.arc._alpha = 100;
      this.full._alpha = 0;
      this.drain._alpha = 0;
   }
};

// ---- our interface (Papyrus: ZP_GadgetBattery) ----------------------------------------------------
// charge 0-100, state 0 charging / 1 full / 2 draining
W.setCharge = function(v, s)
{
   v = Number(v);
   s = Number(s);
   if (isNaN(v))
   {
      return;
   }
   if (isNaN(s))
   {
      s = 0;
   }
   v = Math.max(0, Math.min(100, v));
   if (s == 1 && this.state != 1 && this.shown >= 0)
   {
      this.flashA = 75;
   }
   if (this.shown < 0)
   {
      this.shown = v;
   }
   this.charge = v;
   this.state = s;
   this.drawArc();
};

W.setWanted = function(b)
{
   this.wanted = b == true || b == "true" || Number(b) == 1;
   this.follow();
};

W.setSuppressed = function(b)
{
   this.suppressed = b == true || b == "true" || Number(b) == 1;
   this.follow();
};

W.setLayout = function(radiusK, gapK)
{
   if (!isNaN(Number(radiusK)) && Number(radiusK) > 0)
   {
      this.layout.radiusK = Number(radiusK);
   }
   if (!isNaN(Number(gapK)))
   {
      this.layout.gapK = Number(gapK);
   }
   this.place();
};

// ---- SkyUI widget interface (called by SKI_WidgetBase and the widget loader) ----------------------
W.setRootPath = function(a_path)
{
};

W.setHudMetrics = function(a_hudMetrics)
{
   this.hudMetrics = a_hudMetrics;
};

W.setClientInfo = function(a_clientString)
{
};

W.setModes = function()
{
   var holder = this._parent;
   var hud = _root.HUDMovieBaseInstance;
   var i;
   var k;
   var n = 0;
   for (i = 0; i < this.MODES.length; i++)
   {
      delete holder[this.MODES[i]];
   }
   for (i = 0; i < arguments.length; i++)
   {
      for (k = 0; k < this.MODES.length; k++)
      {
         if (String(arguments[i]).toLowerCase() == this.MODES[k].toLowerCase())
         {
            holder[this.MODES[k]] = true;
            n++;
         }
      }
   }
   if (n == 0 && _global.skse != undefined)
   {
      skse.SendModEvent("SKIWF_widgetError", "NoValidModes", Number(holder._name));
   }
   if (hud != undefined)
   {
      var cur = hud.HUDModes[hud.HUDModes.length - 1];
      holder._visible = holder[cur] == true;
      var found = false;
      for (i = 0; i < hud.HudElements.length; i++)
      {
         if (hud.HudElements[i] == holder)
         {
            found = true;
         }
      }
      if (!found)
      {
         hud.HudElements.push(holder);
      }
   }
};

W.setHAnchor = function(a_hAnchor)
{
};

W.setVAnchor = function(a_vAnchor)
{
};

W.setPositionX = function(a_x)
{
   this.posX = Number(a_x);
   this.place();
};

W.setPositionY = function(a_y)
{
   this.posY = Number(a_y);
   this.place();
};

W.setAlpha = function(a_alpha)
{
   this.userAlpha = Number(a_alpha);
   this.follow();
};

W.tweenTo = function(a_x, a_y, a_duration)
{
   this.posX = Number(a_x);
   this.posY = Number(a_y);
   this.place();
};

W.fadeTo = function(a_alpha, a_duration)
{
   this.setAlpha(a_alpha);
};

W.getWidth = function()
{
   return this._width;
};

W.getHeight = function()
{
   return this._height;
};

W.build();

if (W.host == "hud")
{
   // In the HUD: hidden until SkyUI sends the modes, as SkyUI's own widgets are.
   this._visible = false;
}
else if (W.host == "truehud")
{
   W.place();
   W.follow();
}
else
{
   // Standalone preview: centred, larger, cycling charging -> full -> a cost spent (100, 50, 25%) -> charging.
   W.place = function()
   {
      this._x = Stage.width / 2;
      this._y = Stage.height / 2;
      this._xscale = this._yscale = 160;
   };
   W.follow = function()
   {
      this._visible = true;
   };
   W.demo = 0;
   W.demoState = 0;
   W.demoCosts = [100, 50, 25];
   W.demoUse = 0;
   W.setCharge(0, 0);
   setInterval(function()
   {
      if (W.demoState == 0)
      {
         W.demo = Math.min(100, W.demo + 12.5);
         W.setCharge(W.demo, W.demo >= 100 ? 1 : 0);
         if (W.demo >= 100)
         {
            W.demoState = 1;
         }
      }
      else if (W.demoState == 1)
      {
         W.demoState = 2;
      }
      else
      {
         W.demo = Math.max(0, W.demo - W.demoCosts[W.demoUse % W.demoCosts.length]);
         W.demoUse++;
         W.setCharge(W.demo, 0);
         W.demoState = 0;
      }
   }, 1500);
}
