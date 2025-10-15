from state.devstate import DevState
from bootstrap.scd import bootstrap_scd
from concrete_syntax.textual_od import parser
from concrete_syntax.plantuml import renderer as plantuml
from concrete_syntax.plantuml.make_url import make_url
from framework.conformance import Conformance, render_conformance_check_result

mm_game = open("mm_game.txt").read()
m_game = open("m_game.txt").read()

state = DevState()
mmm = bootstrap_scd(state)
mm = parser.parse_od(
    state,
    m_text=mm_game,
    mm=mmm
)
conf = Conformance(state, mm, mmm)
print(f"Meta-model conformance check: {render_conformance_check_result(conf.check_nominal())}")

m = parser.parse_od(
    state,
    m_text=m_game,
    mm=mm
)
conf = Conformance(state, m, mm)
print(f"Model conformance check: {render_conformance_check_result(conf.check_nominal())}")

uml = "".join(
    [plantuml.render_package("Game Meta-model", plantuml.render_class_diagram(state, mm)),
    plantuml.render_package("Game Model", plantuml.render_object_diagram(state, m, mm)),
    plantuml.render_trace_conformance(state, m, mm)]
)
print(make_url(uml))

#Invalid model
m_invalid = open("nonm_game.txt").read()
m_invalid_obj = parser.parse_od(state, m_text=m_invalid, mm=mm)
conf_invalid = Conformance(state, m_invalid_obj, mm)
print(f"Non-conforming model check: {render_conformance_check_result(conf_invalid.check_nominal())}")

