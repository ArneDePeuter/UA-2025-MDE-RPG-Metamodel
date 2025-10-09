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
            levels = get_outgoing(get_source(this), "hasLevels");
            for level_lnk in levels:
                level = get_target(level_lnk);
                tiles = get_outgoing(level, "hasTiles");
                for tile_lnk in tiles:
                    tile = get_target(tile_lnk);
                    items = get_outgoing(tile, "isOn");
                    for item_lnk in items:
                        item = get_target(item_lnk);
                        if (get_name(item) == "Objective"):
                            points = get_value(get_outgoing(item, "points")[0]);
                            total_points = total_points + points;
            total_points <= 100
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
    
    hasLevels:Association (World -> Level) {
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
    myHero:Hero {
        lives = 3;
    }
    myTile:StandardTile
    otherTile:StandardTile
    
    myLnk:locatedOn (myHero -> myTile)
    adjLnk:adjacentTo (myTile -> otherTile)
    
    myWorld:World
    level1:Level {
        name = "Level 1";
    }
    
    hasTilesLnk1:hasTiles (level1 -> myTile)
    hasTilesLnk2:hasTiles (level1 -> otherTile)
    
    hasLevelsLnk:hasLevels (myWorld -> level1)
    
    myObjective:Objective {
        points = 50;
    }
    objOnLnk:isOn (myObjective -> myTile)
    
    myKey:Key
    myDoor:Door
    hasDoorLnk:hasTiles (level1 -> myDoor)
    doorHasKeyLnk:hasA (myDoor -> myKey)
    doorConnLnk:isConnectedTo (myDoor -> myDoor)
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
