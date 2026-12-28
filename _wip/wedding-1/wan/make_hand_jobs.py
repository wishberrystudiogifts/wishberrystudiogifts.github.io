"""ComfyUI jobs (API format) for the waiter's hand in front of a green wall, from poslovi/ruka-49d.json (same models, same throttling add-on, 4 steps, a saved latent after every step).
Key pictures: ../table/ruka6/ (tools/hand_keys_green.mjs), 832 x 608, to be put in ComfyUI's input folder as ruka6-0-prazno.png, ruka6-1-spustena.png, ruka6-2-koverta.png (POST /upload/image).
  zelena-A: empty wall -> the hand has laid the envelope down (49 pictures, 3 s)      zelena-B: laid down -> the envelope alone (33 pictures, 2 s)
Each clip is two jobs, as learned on 27 Dec: <name>.json samples and saves latents, <name>-slika.json (after POST /free) decodes the 4th one to mp4 + PNG frames.
Usage: make_hand_jobs.py        (writes into poslovi/)"""
import json, os, copy
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poslovi'); base = json.load(open(D + '/ruka-49d.json')); pic = json.load(open(D + '/ruka-49d-samo-slika.json'))
WALL = "Green screen studio footage, static locked-off camera, flat evenly lit green background that never changes. "
ARM = "a waiter's right arm in a black jacket sleeve with a white shirt cuff and a clean white cotton glove"
NEG = "bare skin, extra fingers, fused fingers, deformed hand, two hands, second arm, face, body, camera movement, zoom, shaking, envelope bending, envelope changing colour or shape, text, letters, flicker, morphing, table, objects in the background, shadows on the background, blur, low quality, still picture"
CLIPS = {
  'zelena-A': (49, 'ruka6-0-prazno.png', 'ruka6-1-spustena.png', 281601, WALL + "At first the frame is empty. Then " + ARM + " enters from the right edge of the frame, holding a terracotta envelope with a round cream wax seal by its right edge, the thumb on top and the fingers underneath. In one calm, unhurried, elegant movement the arm reaches in to the left, the wrist bends and the hand lowers the envelope until it lies flat and still, as if laid on a table seen from above. The envelope is stiff paper and keeps its shape and colour. Natural movement of the wrist and fingers, natural wrinkles of the glove."),
  'zelena-B': (33, 'ruka6-1-spustena.png', 'ruka6-2-koverta.png', 281602, WALL + ARM[0].upper() + ARM[1:] + " has just laid a terracotta envelope with a round cream wax seal down and still holds its right edge. The thumb lifts off the envelope, the fingers open and slide out from under its edge, the wrist turns a little, and the arm draws back calmly to the right until it has left the frame. The envelope lies completely still the whole time and never moves. At the end only the envelope is left."),
}
for name, (n, first, last, seed, text) in CLIPS.items():
    j = copy.deepcopy(base); j['8']['inputs']['text'] = text; j['9']['inputs']['text'] = NEG; j['11']['inputs']['image'] = first; j['21']['inputs']['image'] = last
    j['13']['inputs'].update(width=832, height=608, length=n)
    for k in ('31', '32', '33', '34'): j[k]['inputs']['noise_seed'] = seed
    for i, k in enumerate(('51', '52', '53', '54')): j[k]['inputs']['filename_prefix'] = 'wedding1/%s-k%d' % (name, i + 1)
    for k in ('16', '17', '18'): del j[k]                                    # the picture is a job of its own: the decoder needs the memory the sampler still holds
    json.dump(j, open('%s/%s.json' % (D, name), 'w'), ensure_ascii=False, indent=1)
    p = copy.deepcopy(pic); p['40']['inputs']['latent'] = 'wedding1/%s-k4_00001_.latent [output]' % name; p['18']['inputs']['filename_prefix'] = 'wedding1/' + name
    p['60'] = {'class_type': 'SaveImage', 'inputs': {'images': ['16', 0], 'filename_prefix': 'wedding1/%s-kadar' % name}}      # lossless frames: the cut-out is made from these, not from the mp4
    json.dump(p, open('%s/%s-slika.json' % (D, name), 'w'), ensure_ascii=False, indent=1)
    print(name, n, 'pictures', 52 * 38 * ((n - 1) // 4 + 1), 'tokens')
