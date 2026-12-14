/* =====================================================================
   EXAMPLE CIRCUIT FILE. Copy this shape: PAGE, draw functions, SECTIONS.
   ===================================================================== */
const PAGE = {
  title: 'Circuit Wiring',
  intro: 'Every part’s connections in one place. Each one has a drawing and a wire-by-wire list.',
  planned: [],          /* parts not wired yet, shown greyed in the list at the top */
};

/* Example: HC-SR04 ultrasonic sensor on a DE10-Lite, with a 1k/2k divider on the 5 V echo line. */
function hcsr04Drawing() {
  const bb = makeBreadboard();
  const eyes = [135, 295].map(x => `<circle cx="${x}" cy="98" r="50" fill="#c6cbcf" stroke="#8f959a" stroke-width="2"/><circle cx="${x}" cy="98" r="38" fill="#3c4247"/><circle cx="${x}" cy="98" r="14" fill="#62686d"/>`).join('');
  const s = module(66, 28, 298, 132, { name: 'HC-SR04', pins: ['Vcc', 'Trig', 'Echo', 'Gnd'], inner: eyes });
  const [vx, vy] = s.pin('Vcc'), [tx, ty] = s.pin('Trig'), [ex, ey] = s.pin('Echo'), [gx, gy] = s.pin('Gnd');
  const p1 = gpio(1), p2 = gpio(2), p11 = gpio(11), p12 = gpio(12);
  const a3 = bb.hole(3, 'a'), e8 = bb.hole(8, 'e'), a13 = bb.hole(13, 'a'), e13 = bb.hole(13, 'e');
  return de10({ hex: ['', '', '', '0', '2', '0'], hexNote: 'HEX5 to HEX0: distance in cm' }) + s.svg + bb.svg +
    legend(670, 530, [[COL.v5, '5 V power'], [COL.gnd, 'GND'], [COL.SIG[1], 'TRIG: FPGA to sensor, 3.3 V'], [COL.SIG[2], 'ECHO: 5 V before the resistors, 3.3 V after']],
      ['Divider: 5 V × 2 kΩ ÷ (1 kΩ + 2 kΩ) = 3.33 V']) +
    resistor('r1', ...bb.hole(3, 'b'), ...bb.hole(8, 'b'), '1k') +
    resistor('r2', ...bb.hole(8, 'c'), ...bb.hole(13, 'c'), '2k') +
    wire('vcc', COL.v5, `M${vx} ${vy} V220 H218 V${p11[1]} H${p11[0]}`, [[vx, vy], p11]) +
    wire('trig', COL.SIG[1], `M${tx} ${ty} V250 H98 V${p1[1]} H${p1[0]}`, [[tx, ty], p1]) +
    wire('echo', COL.SIG[2], `M${ex} ${ey} V210 H${a3[0]} V${a3[1]}`, [[ex, ey], a3]) +
    wire('gndS', COL.gnd, `M${gx} ${gy} V198 H${a13[0]} V${a13[1]}`, [[gx, gy], a13]) +
    wire('gndB', COL.gnd, `M${e13[0]} ${e13[1]} V342 H${p12[0]} V${p12[1]}`, [e13, p12]) +
    wire('div', COL.SIG[2], `M${e8[0]} ${e8[1]} V332 H${p2[0]} V${p2[1]}`, [e8, p2]) +
    wireLabel(136, 243, COL.SIG[1], 'TRIG') + wireLabel(226, 290, COL.v5, '5 V') + wireLabel(300, 226, COL.SIG[2], 'ECHO 5 V') +
    wireLabel(420, 190, COL.gnd, 'GND') + wireLabel(400, 326, COL.SIG[2], '3.3 V, safe for the FPGA') +
    lead('M753 286 V385') + pill(753, 397, '1 kΩ') + lead('M843 304 V411') + pill(843, 423, '2 kΩ') +
    pinTag(1, 'pin 1 · V10') + pinTag(2, 'pin 2 · W10') + pinTag(11, 'pin 11 · 5 V') + pinTag(12, 'pin 12 · GND');
}

const SECTIONS = [];   /* ↑ this much is page.js. Below: one file per card. */

SECTIONS.push({
  id: 'hcsr04',
  name: 'HC-SR04 ultrasonic sensor',
  job: 'Measures distance. Echo is 5 V, so it reaches the FPGA through a divider.',
  aria: 'HC-SR04 wired to the DE10-Lite GPIO header: Vcc to pin 11, Trig to pin 1, Gnd to pin 12, and Echo through a 1 kΩ / 2 kΩ divider to pin 2.',
  views: {
    bb: {
      label: 'With breadboard',
      draw: hcsr04Drawing,
      /* drawPhone: optional portrait drawing (viewBox phoneBox, default "0 0 400 890").
         Without it, the sheet scrolls sideways on phones. */
      caption: 'Vcc and Trig go straight to the board. Echo and GND go through the breadboard, where the resistors join them.',
      rows: [
        /* [net id, swatch colour, From, Through, To] */
        ['vcc', COL.v5, 'Sensor <b>Vcc</b>', 'Wire', '<b>Pin 11</b> (5 V)'],
        ['trig', COL.SIG[1], 'Sensor <b>Trig</b>', 'Wire', '<b>Pin 1</b> (<code>GPIO_0</code>, FPGA <code>V10</code>)'],
        ['echo', COL.SIG[2], 'Sensor <b>Echo</b>', 'Wire', 'Breadboard <b>a3</b>'],
        ['r1', COL.res, 'Breadboard <b>b3</b>', '1 kΩ resistor', 'Breadboard <b>b8</b>'],
        ['div', COL.SIG[2], 'Breadboard <b>e8</b>', 'Wire', '<b>Pin 2</b> (<code>GPIO_1</code>, FPGA <code>W10</code>)'],
        ['r2', COL.res, 'Breadboard <b>c8</b>', '2 kΩ resistor', 'Breadboard <b>c13</b>'],
        ['gndS', COL.gnd, 'Sensor <b>Gnd</b>', 'Wire', 'Breadboard <b>a13</b>'],
        ['gndB', COL.gnd, 'Breadboard <b>e13</b>', 'Wire', '<b>Pin 12</b> (GND)'],
      ],
    },
  },
  notes: `
    <div class="note warn"><h3>Before you power it</h3>
      <ul><li>Wire with the board unplugged.</li>
      <li>Echo must pass through the resistors. 5 V straight into a 3.3 V pin can damage the FPGA.</li></ul></div>
    <div class="note"><h3>Parts</h3>
      <ul><li>One 1 kΩ and one 2 kΩ resistor</li><li>Female-to-male jumper wires</li></ul></div>`,
});
