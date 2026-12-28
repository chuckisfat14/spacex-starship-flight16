"""Standard R6 StarterCharacter for both places, without a uniform.

The server applies the player's own HumanoidDescription to this rig. On an
offline test account the unadorned classic body and built-in face still work.
"""
from pathlib import Path
import itertools
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'studio'))
from place import I, cf, content, f, flag, item, model, np, partbase, token, vec, xmltag


def starter():
    keys = itertools.count(1)

    def identity():
        return f'RBXAA6CC0DE{next(keys):024X}'

    skin = (247, 204, 162)
    parts = {
        'HumanoidRootPart': ((0, 3, 0), (2, 2, 1), False, 1, skin),
        'Torso': ((0, 3, 0), (2, 2, 1), True, 0, (55, 116, 169)),
        'Head': ((0, 4.5, 0), (2, 1, 1), True, 0, skin),
    }
    for side, s in [('Left', -1), ('Right', 1)]:
        parts[side+' Arm'] = ((1.5*s, 3, 0), (1, 2, 1), False, 0, skin)
        parts[side+' Leg'] = ((.5*s, 1, 0), (1, 2, 1), False, 0, (51, 64, 80))
    refs = {name: identity() for name in parts}
    children = {name: '' for name in parts}

    def joint(name, a, b, p, q, rot):
        return item('Motor6D', name, xmltag('Ref', 'Part0', refs[a]) +
                    xmltag('Ref', 'Part1', refs[b]) + cf(p, rot, 'C0') +
                    cf(q, rot, 'C1') + f('MaxVelocity', .1))

    def attach(p, name, xyz, rot=I):
        children[p] += item('Attachment', name+'Attachment', cf(xyz, rot))

    axis = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]])
    children['HumanoidRootPart'] += joint('RootJoint', 'HumanoidRootPart',
                                          'Torso', (0, 0, 0), (0, 0, 0), axis)
    children['Torso'] += joint('Neck', 'Torso', 'Head', (0, 1, 0),
                                (0, -.5, 0), axis)
    for k, s in [('Left', -1), ('Right', 1)]:
        rot = np.array([[0, 0, s], [0, 1, 0], [-s, 0, 0]])
        children['Torso'] += joint(k+' Shoulder', 'Torso', k+' Arm',
                                    (s, .5, 0), (-.5*s, .5, 0), rot)
        children['Torso'] += joint(k+' Hip', 'Torso', k+' Leg',
                                    (s, -1, 0), (.5*s, 1, 0), rot)
        attach('Torso', k+'Collar', (s, 1, 0))
        attach(k+' Arm', k+'Shoulder', (0, 1, 0))
        attach(k+' Arm', k+'Grip', (0, -1, 0),
               np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]))
        attach(k+' Leg', k+'Foot', (0, -1, 0))
    attach('HumanoidRootPart', 'Root', (0, 0, 0))
    attach('Head', 'Hat', (0, .6, 0))
    attach('Head', 'Hair', (0, .6, 0))
    attach('Head', 'FaceFront', (0, 0, -.6))
    attach('Head', 'FaceCenter', (0, 0, 0))
    attach('Torso', 'BodyFront', (0, 0, -.5))
    attach('Torso', 'BodyBack', (0, 0, .5))
    attach('Torso', 'Neck', (0, 1, 0))
    attach('Torso', 'WaistFront', (0, -1, -.5))
    attach('Torso', 'WaistCenter', (0, -1, 0))
    attach('Torso', 'WaistBack', (0, -1, .5))
    children['Head'] += item('SpecialMesh', 'Mesh', token('MeshType', 0) +
                             vec('Scale', (1.25, 1.25, 1.25)))
    children['Head'] += item('Decal', 'face', token('Face', 5) +
                             content('Texture', 'rbxasset://textures/face.png'))
    nodes = ''
    for name, (pos, size, collide, trans, color) in parts.items():
        attrs = partbase(pos, size, I, collide, trans, color, 256)
        attrs = attrs.replace(flag('Anchored', True), flag('Anchored', False))
        attrs = attrs.replace(flag('CanTouch', False), flag('CanTouch', True))
        if name == 'HumanoidRootPart':
            attrs += xmltag('int', 'RootPriority', 127)
        nodes += item('Part', name, attrs, children[name], refs[name])
    nodes += item('Humanoid', 'Humanoid', token('RigType', 0) +
                  f('HipHeight', 0) + f('WalkSpeed', 16) +
                  token('DisplayDistanceType', 2),
                  item('Animator', 'Animator'))
    return model('StarterCharacter', nodes, refs['HumanoidRootPart'])
