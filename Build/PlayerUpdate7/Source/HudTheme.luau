-- Engine clusters, propellant and vehicle keys always identify the same stage.
-- Only the controls and open panels follow the player's current mode.
local rgb=Color3.fromRGB
local stage={B=rgb(255,194,111),S=rgb(134,223,236)}
local explore={
    accent=stage.B, menu=rgb(23,20,18), choice=rgb(182,116,57), hint=rgb(228,206,183),
    panel=rgb(24,21,19), heading=stage.B, rule=rgb(116,83,52),
    button=rgb(65,44,28), buttonText=stage.B, chart=rgb(16,13,11),
    axis=rgb(201,145,86), secondary=rgb(225,206,187), dim=rgb(184,155,127),
}
local launch={
    accent=stage.S, menu=rgb(10,17,24), choice=rgb(104,142,169), hint=rgb(188,210,221),
    panel=rgb(11,19,27), heading=rgb(244,248,252), rule=rgb(57,77,90),
    button=rgb(32,49,62), buttonText=rgb(244,248,252), chart=rgb(5,13,21),
    axis=rgb(101,135,155), secondary=rgb(188,208,225), dim=rgb(133,157,172),
}
return {stage=stage,explore=explore,launch=launch}
