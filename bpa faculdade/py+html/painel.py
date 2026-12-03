"""painel.py - Gera o painel (um unico arquivo HTML) para quem nao e tecnico.

Todos os numeros e textos do painel vem dos dados calculados (resultados, requisitos,
produtores, relatorio de limpeza). Nada e digitado a mao no HTML.
"""
from datetime import date
from html import escape
import json

NIVEIS = {"reprovado": ("Sem nível", "rep"), "padrao": ("Padrão", "pad"), "ouro": ("Ouro", "our")}

CSS = """
:root{--bg:#f3ece4;--card:#fffaf5;--ink:#2b1d15;--mut:#7a6556;--line:#e2d5c8;--brand:#4a3224;--hov:#f0e4d8;
--rep:#9a3d2c;--pad:#a9712f;--our:#c9a032;--rep-t:#f3dcd5;--pad-t:#f2e2cf;--our-t:#f5ebc8;
--rep-x:#8a3223;--pad-x:#7e4f1a;--our-x:#77590a}
@media (prefers-color-scheme:dark){:root{--bg:#1c1511;--card:#261d17;--ink:#f0e6dc;--mut:#b3a191;--line:#3b2e25;--brand:#2a1d15;--hov:#31251d;
--rep:#d9806a;--pad:#d09a5f;--our:#e6c25a;--rep-t:#3d2520;--pad-t:#3a2c1c;--our-t:#3a3216;
--rep-x:#d9806a;--pad-x:#d09a5f;--our-x:#e6c25a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,Roboto,sans-serif;font-variant-numeric:tabular-nums}
header{background:var(--brand);color:#fff;padding:28px 20px 30px}
.wrap{max-width:1120px;margin:auto;padding:0 16px}header .wrap{padding:0}
h1{margin:0 0 6px;font-size:clamp(1.6rem,4vw,2.3rem);font-weight:700;letter-spacing:-.02em;line-height:1.15}
header p{margin:0;opacity:.85;max-width:60ch}
section{margin:36px 0}
h2{margin:0 0 4px;font-size:1.3rem;letter-spacing:-.01em}
.sub{color:var(--mut);margin:0 0 16px;max-width:75ch}
.box{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px}
.hero{margin-top:-18px;position:relative}
.hero .lead{font-size:clamp(1.15rem,2.6vw,1.5rem);margin:0 0 16px;max-width:42ch;line-height:1.3}
.hero .lead b{font-size:1.45em;letter-spacing:-.02em}
.nivbar{display:flex;height:34px;border-radius:6px;overflow:hidden;gap:2px}
.seg{min-width:6px}.rep{background:var(--rep)}.pad{background:var(--pad)}.our{background:var(--our)}
.legenda{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:12px}
.legenda b{display:block;font-size:1.7rem;line-height:1.1}.legenda span{color:var(--mut);font-size:.9rem}
.legenda b.rep{color:var(--rep-x);background:none}.legenda b.pad{color:var(--pad-x);background:none}.legenda b.our{color:var(--our-x);background:none}
.linha{display:grid;grid-template-columns:150px 1fr 52px;align-items:center;gap:10px;margin:8px 0}
.barra{display:flex;height:24px;background:var(--hov);border-radius:5px;overflow:hidden}.barra span{display:block}
.linha .n{text-align:right;font-weight:700}
.chaves{display:flex;flex-wrap:wrap;gap:6px 18px;margin-top:14px;color:var(--mut);font-size:.88rem}
.chaves i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px}
.rolar{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:760px;font-size:.92rem}
th,td{text-align:left;padding:10px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--mut);font-weight:600;font-size:.82rem;background:var(--card);position:sticky;top:0}
tbody tr:hover{background:var(--hov)}td small{display:block;color:var(--mut);font-size:.8rem}
.n{text-align:right;white-space:nowrap}th.n{text-align:right}.pos{color:var(--mut);font-weight:700;width:34px}
.p{display:inline-block;padding:1px 9px;border-radius:99px;font-size:.8rem;font-weight:600;white-space:nowrap}
.p.rep{background:var(--rep-t);color:var(--rep-x)}.p.pad{background:var(--pad-t);color:var(--pad-x)}.p.our{background:var(--our-t);color:var(--our-x)}
.seta{margin:0 5px;color:var(--mut)}
.falta{display:inline-grid;place-items:center;min-width:28px;height:28px;border-radius:50%;background:var(--hov);font-weight:700}
.pend{list-style:none;margin:0;padding:0;font-size:.85rem}.pend li{margin:0 0 4px}.pend b{color:var(--pad-x);margin-right:4px}
.pend small{display:inline;margin-left:6px}.mut{color:var(--mut)}
.busca{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px}
input,select{flex:1 1 260px;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit}
.fin-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin-bottom:16px}.fin-card{background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:14px}.fin-card span{display:block;color:var(--mut);font-size:.88rem}.fin-card strong{font-size:1.45rem}.fin-total{font-size:clamp(1.6rem,4vw,2.2rem);font-weight:800}.fin-positivo{color:#26834a}.fin-negativo{color:var(--rep-x)}
.filtros{display:flex;gap:6px;flex-wrap:wrap}
.filtros button{font:inherit;font-size:.88rem;padding:6px 13px;border-radius:99px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.filtros button[aria-pressed=true]{background:var(--brand);color:#fff;border-color:var(--brand)}
#cnt{color:var(--mut);font-size:.88rem;margin:0 0 8px}
.lista{max-height:520px;overflow:auto;border:1px solid var(--line);border-radius:8px}.lista table{border:0}
details summary{cursor:pointer;color:var(--pad-x);font-weight:600}details[open] summary{margin-bottom:6px}
.regras{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}
.regras p{margin:0}.regras h3{margin:0 0 4px;font-size:1rem}
footer{color:var(--mut);font-size:.84rem;padding:8px 0 40px}
a:focus-visible,button:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid var(--our);outline-offset:2px}
@media (max-width:600px){.linha{grid-template-columns:96px 1fr 40px}.legenda b{font-size:1.3rem}}
"""

JS = """
var q=document.getElementById('busca'),cnt=document.getElementById('cnt'),nv='';
var tb=document.querySelectorAll('#tab tbody tr'),bt=document.querySelectorAll('.filtros button');
function f(){var t=q.value.toLowerCase(),c=0;
tb.forEach(function(r){var ok=(!nv||r.dataset.n===nv)&&r.textContent.toLowerCase().indexOf(t)>-1;r.hidden=!ok;if(ok)c++});
cnt.textContent='Mostrando '+c+' de '+tb.length+' produtores';}
q.addEventListener('input',f);
bt.forEach(function(b){b.addEventListener('click',function(){nv=b.dataset.n;
bt.forEach(function(x){x.setAttribute('aria-pressed',x===b)});f();});});
f();
var produtorFin=document.getElementById('produtor-fin'),periodoFin=document.getElementById('periodo-fin');
var totalAtual=document.getElementById('total-atual'),comparacoes=document.getElementById('comparacoes-fin'),nomeFin=document.getElementById('nome-fin');
var dadosFin=__DADOS_FINANCEIROS__;
function moeda(v){return v.toLocaleString('pt-BR',{style:'currency',currency:'BRL'});}
function atualizarFinanceiro(){
 var d=dadosFin[produtorFin.value],meses=Number(periodoFin.value);
 if(!d){totalAtual.textContent='Sem dados financeiros';comparacoes.innerHTML='';nomeFin.textContent='';return;}
 var litros=d.volume*d.dias*meses,atual=d.bonus[d.nivel]*litros;
 nomeFin.textContent=d.nome+' · '+d.nivelLabel+' · '+d.volume.toLocaleString('pt-BR')+' litros/dia';
 totalAtual.textContent=moeda(atual);
 comparacoes.innerHTML=['reprovado','padrao','ouro'].map(function(n){
  var valor=d.bonus[n]*litros,dif=valor-atual,rot={reprovado:'Sem nível',padrao:'Padrão',ouro:'Ouro'}[n];
  return '<div class="fin-card"><span>Se estivesse no nível '+rot+'</span><strong>'+moeda(valor)+'</strong><span class="'+(dif>=0?'fin-positivo':'fin-negativo')+'">'+(dif>0?'+':'')+moeda(dif)+' em relação ao atual</span></div>';
 }).join('');
}
produtorFin.addEventListener('change',atualizarFinanceiro);periodoFin.addEventListener('change',atualizarFinanceiro);atualizarFinanceiro();
"""


def brl(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def num(v):
    return f"{v:,}".replace(",", ".")


def prazo(meses, dias_mes):
    """Prazo de retorno em linguagem simples: dias quando e menos de 1 mes."""
    dias = meses * dias_mes
    if dias < 1:
        return "menos de 1 dia"
    if meses < 1:
        return f"{round(dias)} dias"
    return f"{meses:.1f}".replace(".", ",") + " meses"


def pill(nivel):
    rot, cls = NIVEIS[nivel]
    return f"<span class='p {cls}'>{rot}</span>"


def subida(res):
    return pill(res["nivel"]) + "<span class='seta'>→</span>" + pill(res["proximo"])


def _itens(res, req):
    return "".join(f"<li><b>{r}</b>{escape(req[r]['descricao'])}<small>{escape(req[r]['pilar'])}</small></li>"
                   for r in res["pendencias"])


def _linha_visita(pos, pid, res, prod, req, dias_mes, com_retorno):
    p = prod[pid]
    extra = ""
    if com_retorno:
        extra = (f"<td class='n'>{brl(res['ganho_mes'])}</td>"
                 f"<td class='n'><b>{prazo(res['payback_meses'], dias_mes)}</b></td>")
    return (f"<tr><td class='pos'>{pos}</td>"
            f"<td><b>{escape(p['nome'])}</b><small>{escape(p['municipio'])} · {pid}</small></td>"
            f"<td>{subida(res)}</td><td><span class='falta'>{res['distancia']}</span></td>"
            f"<td><ul class='pend'>{_itens(res, req)}</ul></td><td class='n'>{brl(res['custo'])}</td>{extra}</tr>")


def _linha_busca(pid, res, p, req):
    n = res["distancia"]
    if res["pendencias"]:
        det = (f"<details><summary>{n} pendência{'s' if n > 1 else ''}</summary>"
               f"<ul class='pend'>{_itens(res, req)}</ul></details>")
    else:
        det = "<span class='mut'>Nenhuma, já está no nível mais alto</span>"
    return (f"<tr data-n='{res['nivel']}'><td>{pid}</td><td>{escape(p['nome'])}</td><td>{escape(p['municipio'])}</td>"
            f"<td>{pill(res['nivel'])}</td><td class='n'>{n}</td><td>{det}</td></tr>")


def gerar_html(dados, resultados, dist, perto, rapido, caminho):
    req, prod, dias_mes = dados["requisitos"], dados["produtores"], dados["dias_mes"]
    total = len(resultados)
    div = total or 1
    por_nivel = {n: sum(1 for r in resultados.values() if r["nivel"] == n) for n in NIVEIS}
    maximo = max((v["total"] for v in dist.values()), default=1) or 1
    datas = [r["data_visita"] for r in resultados.values()]
    periodo = f"{min(datas):%d/%m/%Y} a {max(datas):%d/%m/%Y}" if datas else "-"

    # regras (contagens vindas dos requisitos, nao digitadas)
    padrao = [r for r in req.values() if r["nivel"] == "PADRAO"]
    n_pilares, n_padrao, n_ouro = len({r["pilar"] for r in padrao}), len(padrao), len(req) - len(padrao)

    # resumo: barra proporcional dos tres niveis
    ordem = ("reprovado", "padrao", "ouro")
    seg = "".join(f"<div class='seg {NIVEIS[n][1]}' style='flex:{por_nivel[n]}' title='{NIVEIS[n][0]}: {por_nivel[n]}'></div>"
                  for n in ordem if por_nivel[n])
    leg = "".join(f"<div><b class='{NIVEIS[n][1]}'>{num(por_nivel[n])}</b>"
                  f"<span>{'sem nível ainda' if n == 'reprovado' else 'no nível ' + NIVEIS[n][0]} ({por_nivel[n] / div:.0%})</span></div>"
                  for n in ordem)
    uma = dist["1"]["total"]

    # pendencias que faltam
    barras = ""
    for f, v in dist.items():
        segs = "".join(f"<span class='{NIVEIS[n][1]}' style='width:{v[n] / maximo * 100:.2f}%' title='{NIVEIS[n][0]}: {v[n]}'></span>"
                       for n in ("ouro", "padrao", "reprovado") if v[n])
        rot = "Já no nível mais alto" if f == "0" else ("Falta 1" if f == "1" else f"Faltam {f}")
        barras += f"<div class='linha'><div>{rot}</div><div class='barra'>{segs}</div><div class='n'>{num(v['total'])}</div></div>"

    cab = ("<th>#</th><th>Produtor</th><th>Sobe de → para</th><th>Faltam</th>"
           "<th>O que corrigir</th><th class='n'>Custo para corrigir</th>")
    t_perto = "".join(_linha_visita(i, pid, r, prod, req, dias_mes, False) for i, (pid, r) in enumerate(perto, 1))
    t_rapido = "".join(_linha_visita(i, pid, r, prod, req, dias_mes, True) for i, (pid, r) in enumerate(rapido, 1))
    busca = "".join(_linha_busca(pid, r, prod[pid], req)
                    for pid, r in sorted(resultados.items(), key=lambda x: (x[1]["distancia"], x[0])))
    limpeza = "".join(f"<tr><td>{escape(a)}</td><td>{escape(d)}</td><td class='n'>{num(q)}</td><td>{escape(ac)}</td></tr>"
                      for a, d, q, ac in dados["relatorio"].itens)
    chaves = "".join(f"<span><i class='{NIVEIS[n][1]}'></i>{t}</span>" for n, t in
                     (("reprovado", "Sem nível (próximo passo: Padrão)"), ("padrao", "Padrão (próximo passo: Ouro)"),
                      ("ouro", "Ouro (já no topo)")))
    financeiros = {}
    for pid, r in resultados.items():
        volume = r.get("volume_dia")
        if volume:
            financeiros[pid] = {"nome": prod[pid]["nome"], "nivel": r["nivel"],
                                "nivelLabel": NIVEIS[r["nivel"]][0], "volume": volume,
                                "dias": dias_mes, "bonus": dados["bonus"]}
    opcoes_fin = "".join(f"<option value='{escape(pid)}'>{escape(prod[pid]['nome'])} ({pid})</option>"
                         for pid in sorted(financeiros, key=lambda x: prod[x]["nome"]))
    js_financeiros = json.dumps(financeiros, ensure_ascii=False).replace("</", "<\\/")
    js = JS.replace("__DADOS_FINANCEIROS__", js_financeiros)

    corpo = f"""<header><div class="wrap"><h1>Quem está perto de subir de nível?</h1>
<p>Boas Práticas Agropecuárias (BPA) em produtores de leite. Visitas de {periodo}.</p></div></header>
<main class="wrap">
<section class="hero"><div class="box">
<p class="lead"><b>{num(uma)}</b> dos {num(total)} produtores estão a apenas 1 pendência de subir de nível.</p>
<div class="nivbar" role="img" aria-label="Produtores por nível">{seg}</div>
<div class="legenda">{leg}</div></div></section>

<section><h2>Quantas pendências faltam para subir?</h2>
<p class="sub">Cada barra reúne os produtores que precisam corrigir o mesmo número de itens para chegar ao próximo nível.</p>
<div class="box">{barras}<div class="chaves">{chaves}</div></div></section>

<section><h2>Decisão 1 · Quem visitar primeiro</h2>
<p class="sub">Os {len(perto)} produtores ativos mais perto de subir: menos pendências primeiro e, em caso de empate, o que se paga mais rápido. A visita não garante a promoção: o produtor precisa corrigir os itens.</p>
<div class="box rolar"><table><thead><tr>{cab}</tr></thead><tbody>{t_perto}</tbody></table></div></section>

<section><h2>Decisão 2 · Próximas {len(rapido)} visitas: onde o investimento se paga mais rápido</h2>
<p class="sub">Se der para fazer mais visitas: os próximos produtores (fora da lista acima) em que o custo de corrigir é recuperado mais rápido pelo bônus extra por mês (litros por dia × {dias_mes} dias).</p>
<div class="box rolar"><table><thead><tr>{cab}<th class="n">Bônus a mais por mês</th><th class="n">Se paga em</th></tr></thead><tbody>{t_rapido}</tbody></table></div></section>

<section><h2>Consulte um produtor</h2>
<p class="sub">Busque por nome, código, município ou item a corrigir, e filtre por nível.</p>
<div class="box"><div class="busca"><input id="busca" type="search" placeholder="Digite para buscar…" aria-label="Buscar produtor">
<div class="filtros"><button data-n="" aria-pressed="true">Todos</button><button data-n="ouro" aria-pressed="false">Ouro</button>
<button data-n="padrao" aria-pressed="false">Padrão</button><button data-n="reprovado" aria-pressed="false">Sem nível</button></div></div>
<p id="cnt" aria-live="polite"></p>
<div class="lista"><table id="tab"><thead><tr><th>Código</th><th>Nome</th><th>Município</th><th>Nível</th><th class="n">Faltam</th><th>O que corrigir</th></tr></thead>
<tbody>{busca}</tbody></table></div></div></section>

<section><h2>Total financeiro do produtor</h2>
<p class="sub">Selecione um produtor e um período para estimar quanto ele recebe de bônus BPA no nível atual e quanto receberia em cada nível. O cálculo usa o volume diário cadastrado e os bônus por litro da base.</p>
<div class="box"><div class="fin-grid">
<label>Produtor<select id="produtor-fin">{opcoes_fin}</select></label>
<label>Período<select id="periodo-fin"><option value="1">1 mês</option><option value="3">3 meses</option><option value="6">6 meses</option><option value="12" selected>1 ano</option></select></label>
</div><p id="nome-fin" class="mut"></p><div class="fin-card"><span>Total estimado no nível atual</span><div id="total-atual" class="fin-total">—</div></div>
<div id="comparacoes-fin" class="fin-grid" style="margin-top:12px"></div>
<p class="mut">Estimativa de bônus adicional, não faturamento total do leite. Considera volume constante durante todo o período ({dias_mes} dias por mês); não inclui custos, variações de produção ou eventuais mudanças nas regras do bônus.</p>
</div></section>

<section><h2>Como a classificação funciona</h2>
<div class="box"><div class="regras">
<div><h3>Padrão</h3><p>No máximo <b>1 erro por pilar</b> entre os {n_padrao} requisitos do Padrão ({n_pilares} pilares). Erros em pilares diferentes ainda passam; dois erros no mesmo pilar reprovam.</p></div>
<div><h3>Ouro</h3><p><b>Nenhum erro</b> nos requisitos do Padrão e no máximo <b>1 erro</b> entre os {n_ouro} requisitos exclusivos do Ouro (aqui a contagem é no total).</p></div></div>
<details style="margin-top:16px"><summary>Como os dados foram limpos</summary><div class="rolar"><table><thead><tr><th>Arquivo</th><th>Problema encontrado</th><th class="n">Qtd.</th><th>O que foi feito</th></tr></thead><tbody>{limpeza}</tbody></table></div></details></div></section>
<footer>Painel gerado automaticamente em {date.today():%d/%m/%Y} a partir dos arquivos CSV da base de dados.</footer>
</main>"""

    html = ('<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Quem está perto de subir de nível?</title><style>' + CSS + '</style></head><body>'
            + corpo + '<script>' + js + '</script></body></html>')
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(html)
