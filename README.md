# RPG Metamodel

Assignment for the Model Driven Engineering course at the University of Antwerp. A metamodel for a dungeon RPG (worlds, levels, tiles, doors, keys and objectives) with constraints such as "doors connect different levels" and "objectives are worth at most 100 points together". A conforming model and several non-conforming models show that the conformance checker catches each violation.

The metamodel is in [`mm_game.txt`](./mm_game.txt), the models in [`m_game.txt`](./m_game.txt) and [`nonm_game.txt`](./nonm_game.txt). The report can be found [here](./MDE%20Assignment%202.pdf) and the class diagram [here](./plantuml.pdf).

Built on muMLE, the modelling framework used in the course. Run the scripts from within a muMLE checkout so its packages can be imported.
