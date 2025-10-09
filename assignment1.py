from state.devstate import DevState
from bootstrap.scd import bootstrap_scd
from concrete_syntax.textual_od import parser
from concrete_syntax.plantuml import make_url as url_maker, renderer as plantuml
from framework.conformance import Conformance, render_conformance_check_result

mm_game = """
    ## Classes ##
    Hero:Class {
        # There is exactly one Hero
        lower_cardinality = 1;
        upper_cardinality = 1;
    }
    
    Tile:Class {
        abstract = True;
    }
    StandardTile:Class
    standardTileInh:Inheritance (StandardTile -> Tile)
    Trap:Class
    trapInh:Inheritance (Trap -> Tile)
    Door:Class
    doorInh:Inheritance (Door -> Tile)
    Obstacle:Class
    obstacleInh:Inheritance (Obstacle -> Tile)
    
    World:Class {
        # There is exactly one World
        lower_cardinality = 1;
        upper_cardinality = 1;
        # All objectives together have at most 100 points
        constraint = ```
            total_points = 0;
            levels = get_outgoing(this, "hasLevel");
            for level_lnk in levels:
                level = get_target(level_lnk);
                tiles = get_outgoing(level, "hasTiles");
                for tile_lnk in tiles:
                    tile = get_target(tile_lnk);
                    items = get_incoming(tile, "isOn");
                    for item_lnk in items:
                        item = get_source(item_lnk);
                        if (get_type_name(item) == "Objective"):
                            points = get_value(get_slot(item, "points"));
                            total_points = total_points + points;
            total_points <= 100;
        ```;
    }
    
    Level:Class
    
    Item: Class {
        abstract = True;
    }
    Key:Class
    keyInh:Inheritance (Key -> Item)
    Objective:Class
    objectiveInh:Inheritance (Objective -> Item)

    ## Attributes ##
    
    Hero_lives:AttributeLink (Hero -> Integer) {
        # Every Hero has a non-neg number of lives
        # Integer is non-neg
        name = "lives";
        optional = False;
    }
    
    Objective_points:AttributeLink (Objective -> Integer) {
        # Every Objective has a positive number of points at most 100
        name = "points";
        optional = False;
        constraint = ```
            points = get_value(get_target(this));
            points > 0 and points <= 100
        ```;
    }

    locatedOn:Association (Hero -> Tile) {
        # A hero must be on a Tile
        target_lower_cardinality = 1;
        target_upper_cardinality = 1;
    }
    
    hasLevel:Association (World -> Level) {
        # A World has one or more Levels
        target_lower_cardinality = 1;
    }
    
    Level_name:AttributeLink (Level -> String) {
        # Every Level has a name
        name = "name";
        optional = False;
    }
    
    hasTiles:Association (Level -> Tile) {
        # A Level has one or more Tiles, and each Tile is in exactly one Level
        target_lower_cardinality = 1;
        source_lower_cardinality = 1;
        source_upper_cardinality = 1;
    }
    
    adjacentTo:Association (Tile -> Tile) {
        target_lower_cardinality = 0;
        target_upper_cardinality = 4;
        constraint = ```
            tile_in = get_source(this);
            tile_out = get_target(this);
            level_in = get_source(get_incoming(tile_in, "hasTiles")[0]);
            level_out = get_source(get_incoming(tile_out, "hasTiles")[0]);
            level_in == level_out
        ```;
    }
    
    isOn:Association (Item -> StandardTile) {
        target_lower_cardinality = 0;
        target_upper_cardinality = 1;
    }
    
    hasA:Association (Door -> Key) {
        target_lower_cardinality = 1;
        target_upper_cardinality = 1;
        source_lower_cardinality = 1;
        source_upper_cardinality = 1;
    }
    
    isConnectedTo:Association (Door -> Door) {
        target_lower_cardinality = 1;
        target_upper_cardinality = 1;
        source_lower_cardinality = 1;
        source_upper_cardinality = 1;
        # must be connected to the same level
        constraint = ```
            door_in = get_source(this);
            door_out = get_target(this);
            level_in = get_source(get_incoming(door_in, "hasTiles")[0]);
            level_out = get_source(get_incoming(door_out, "hasTiles")[0]);
            level_in == level_out
        ```;
    }
        
"""

m_game = """
        # ==== WORLD (single) ====
        world:World
        
        # ==== LEVEL 1 ====
        level1:Level { name = "Level 1"; }
        L1_A:StandardTile
        L1_B:StandardTile
        L1_C:StandardTile
        L1_Trap:Trap
        L1_Obs:Obstacle
        L1_DoorA:Door
        L1_DoorB:Door
        
        # membership (each Tile exactly one Level; Level has ≥1 Tiles)
        hasLevel_w_l1:hasLevel (world -> level1)
        hasTiles_l1_a:hasTiles (level1 -> L1_A)
        hasTiles_l1_b:hasTiles (level1 -> L1_B)
        hasTiles_l1_c:hasTiles (level1 -> L1_C)
        hasTiles_l1_tr:hasTiles (level1 -> L1_Trap)
        hasTiles_l1_ob:hasTiles (level1 -> L1_Obs)
        hasTiles_l1_da:hasTiles (level1 -> L1_DoorA)
        hasTiles_l1_db:hasTiles (level1 -> L1_DoorB)
        
        # within-level adjacency (≤4 targets each; all same-level by constraint)
        adj_l1_ab:adjacentTo (L1_A -> L1_B)
        adj_l1_ba:adjacentTo (L1_B -> L1_A)
        adj_l1_bc:adjacentTo (L1_B -> L1_C)
        adj_l1_cb:adjacentTo (L1_C -> L1_B)
        adj_l1_a_tr:adjacentTo (L1_A -> L1_Trap)
        adj_l1_tr_a:adjacentTo (L1_Trap -> L1_A)
        adj_l1_c_da:adjacentTo (L1_C -> L1_DoorA)
        adj_l1_da_c:adjacentTo (L1_DoorA -> L1_C)
        
        # doors (each door connected to exactly one door, within same level)
        conn_l1_da_db:isConnectedTo (L1_DoorA -> L1_DoorB)
        conn_l1_db_da:isConnectedTo (L1_DoorB -> L1_DoorA)
        
        # items (only on StandardTile) + door→key 1-1 links
        KeyA:Key
        KeyB:Key
        Obj1:Objective { points = 40; }   # contributes to global ≤ 100
        
        isOn_keyA:isOn (KeyA -> L1_B)
        isOn_keyB:isOn (KeyB -> L1_C)
        isOn_obj1:isOn (Obj1 -> L1_C)
        
        door_has_keyA:hasA (L1_DoorA -> KeyA)
        door_has_keyB:hasA (L1_DoorB -> KeyB)
        
        # ==== LEVEL 2 ====
        level2:Level { name = "Level 2"; }
        L2_A:StandardTile
        L2_B:StandardTile
        L2_DoorC:Door
        L2_DoorD:Door
        
        hasLevel_w_l2:hasLevel (world -> level2)
        hasTiles_l2_a:hasTiles (level2 -> L2_A)
        hasTiles_l2_b:hasTiles (level2 -> L2_B)
        hasTiles_l2_dc:hasTiles (level2 -> L2_DoorC)
        hasTiles_l2_dd:hasTiles (level2 -> L2_DoorD)
        
        # adjacency (kept within level 2)
        adj_l2_ab:adjacentTo (L2_A -> L2_B)
        adj_l2_ba:adjacentTo (L2_B -> L2_A)
        adj_l2_a_dc:adjacentTo (L2_A -> L2_DoorC)
        adj_l2_dd_b:adjacentTo (L2_DoorD -> L2_B)
        
        # doors level 2
        conn_l2_dc_dd:isConnectedTo (L2_DoorC -> L2_DoorD)
        conn_l2_dd_dc:isConnectedTo (L2_DoorD -> L2_DoorC)
        
        # items + objectives (sum points = 40 + 30 + 30 = 100)
        KeyC:Key
        KeyD:Key
        Obj2:Objective { points = 30; }
        Obj3:Objective { points = 30; }
        
        isOn_keyC:isOn (KeyC -> L2_A)
        isOn_keyD:isOn (KeyD -> L2_B)
        isOn_obj2:isOn (Obj2 -> L2_A)
        isOn_obj3:isOn (Obj3 -> L2_B)
        
        door_has_keyC:hasA (L2_DoorC -> KeyC)
        door_has_keyD:hasA (L2_DoorD -> KeyD)
        
        # ==== HERO (single) ====
        hero:Hero { lives = 3; }
        hero_on:locatedOn (hero -> L1_A)
"""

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
print(url_maker.make_url(uml))
