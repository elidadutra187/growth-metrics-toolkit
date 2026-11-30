'use strict';
const defaults = { revenue: 12000, spend: 3000, sales: 1000, customers: 40, margin: 45, fixed: 500 };
const money = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });
const fields = Object.keys(defaults);
const input = Object.fromEntries(fields.map(id => [id, document.getElementById(id)]));
const outputs = ['cac', 'roas', 'contribution'].map(id => document.getElementById(id));
function update() {
  const values = Object.fromEntries(fields.map(id => [id, input[id].valueAsNumber]));
  const valid = fields.every(id => Number.isFinite(values[id]) && values[id] >= 0) &&
    Number.isInteger(values.customers) && values.margin <= 100;
  document.getElementById('error').hidden = valid;
  for (const id of fields) input[id].setAttribute('aria-invalid', String(!input[id].validity.valid));
  const bars = document.getElementById('bars');
  bars.replaceChildren();
  if (!valid) { outputs.forEach(output => { output.textContent = '—'; }); return; }
  const { revenue, spend, sales, customers, margin, fixed } = values;
  const acquisitionCost = spend + sales;
  const gross = revenue * margin / 100;
  const contribution = gross - acquisitionCost - fixed;
  if (![acquisitionCost, gross, contribution].every(Number.isFinite)) {
    document.getElementById('error').hidden = false;
    outputs.forEach(output => { output.textContent = '—'; });
    return;
  }
  outputs[0].textContent = customers ? money.format(acquisitionCost / customers) : 'Indefinido';
  outputs[1].textContent = spend ? (revenue / spend).toLocaleString('pt-BR', { maximumFractionDigits: 2 }) + '×' : 'Indefinido';
  outputs[2].textContent = money.format(contribution);
  for (const [name, amount] of [['Receita após custo do produto', gross], ['Aquisição: marketing + vendas', acquisitionCost], ['Outros custos incluídos', fixed]]) {
    const row = document.createElement('div'); row.className = 'bar-row';
    const caption = document.createElement('div');
    const label = document.createElement('span'); label.textContent = name;
    const value = document.createElement('span'); value.textContent = money.format(amount);
    caption.append(label, value);
    const track = document.createElement('div'); track.className = 'track'; track.setAttribute('aria-hidden', 'true');
    const fill = document.createElement('div'); fill.className = 'fill'; fill.style.width = (revenue ? Math.min(100, amount / revenue * 100) : 0) + '%';
    track.append(fill); row.append(caption, track); bars.append(row);
  }
}
document.getElementById('inputs').addEventListener('submit', event => event.preventDefault());
document.getElementById('inputs').addEventListener('input', update);
document.getElementById('reset').addEventListener('click', () => { fields.forEach(id => { input[id].value = defaults[id]; }); update(); });
update();
