# The Fog Wood: the Lightborn's lines

Seven dead gods the fog gives a shape to, one every fifth wave (5, 10, ... 35), in this order. Record each line
as `<name>.mp3` (or `.wav`), then `python src/FogWood/tools/03-install-rogue-voice.py --set lightborn --src <folder>`
installs them. Lines are the texts in the records: change a line in `tools/07-build-lightborn.py` (LIGHTBORN)
and rebuild if the recording says something else, so the lip sync and the subtitle match.

The seven are Enderal's own: its book of the Lightborn names Tyr (father of the gods), Irlanda (judgment), Saldrin
(knowledge and progress), Morala (language and commerce), Esara (memories), Erodan (wisdom and the old rites) and
Malphas (the guardian of the gods).

## 1. Tyr, Father of the Lightborn (wave 5)

Voice folder `Sound\Voice\Zenderal - Fog Wood.esp\VT_Male_Keeper_01\` (male voice; the face is Enderal's own).

| Recording | When | Line |
|---|---|---|
| `tyr_arrive` | as the fog takes their shape (scripted, 1.5 s after they appear) | I was Tyr. Father of the Lightborn, lord of Inodan at the edge of the world. The fog remembers my banners... so raise your blade, and let us see what it remembers of you. |
| `tyr_wounded` | at half Health (scripted, once) | Blood? From this shape? The fog is thorough... Standards! Hold the line! |
| `tyr_attack_1` | on an attack (random with attack_2) | Inodan! |
| `tyr_attack_2` | on an attack (random with attack_1) | Hold the line! |
| `tyr_power` | on a power attack | Kneel before the Father! |
| `tyr_taunt_1` | a taunt (random with taunt_2) | I commanded armies before your ancestors learned to count. Form up, or die alone. |
| `tyr_taunt_2` | a taunt (random with taunt_1) | Break my standards if you can. My soldiers have no fear left to lose. |
| `tyr_death` | dying | Dead again... and still no son to carry the banner. Take it... take it, then... |

## 2. Esara, Goddess of Memories (wave 10)

Voice folder `Sound\Voice\Zenderal - Fog Wood.esp\VT_Female_Mage01\` (female voice; the face is Enderal's own).

| Recording | When | Line |
|---|---|---|
| `esara_arrive` | as the fog takes their shape (scripted, 1.5 s after they appear) | You are early. Or late... from the halls of memory it is hard to tell. I am Esara. I kept every hour the gods ever lived. Here the fog keeps mine. |
| `esara_wounded` | at half Health (scripted, once) | Let me turn the hour back. Stop me, if you can read the moment. |
| `esara_attack_1` | on an attack (random with attack_2) | Too slow. |
| `esara_attack_2` | on an attack (random with attack_1) | I remember this. |
| `esara_power` | on a power attack | Your moment has passed! |
| `esara_taunt_1` | a taunt (random with taunt_2) | I have seen this fight end a hundred ways. In most of them you die standing exactly there. |
| `esara_taunt_2` | a taunt (random with taunt_1) | Move, mortal. The strike is already falling. |
| `esara_death` | dying | So this is the hour the fog kept for me... I remember it now. |

## 3. Morala, The Word of Kilé (wave 15)

Voice folder `Sound\Voice\Zenderal - Fog Wood.esp\VT_Female_Noblewoman01\` (female voice; the face is Enderal's own).

| Recording | When | Line |
|---|---|---|
| `morala_arrive` | as the fog takes their shape (scripted, 1.5 s after they appear) | Every soul on Vyn speaks because of me. I gave them the Word... and they used it to pray to a corpse. I am Morala. Let the groves of Kilé grow once more. |
| `morala_wounded` | at half Health (scripted, once) | Grow... grow! Feed me, my children of root and spore! |
| `morala_attack_1` | on an attack (random with attack_2) | Wither! |
| `morala_attack_2` | on an attack (random with attack_1) | Take root! |
| `morala_power` | on a power attack | Give me your life! |
| `morala_taunt_1` | a taunt (random with taunt_2) | Burn my growths if you must. Each one I plant drinks a little more of you. |
| `morala_taunt_2` | a taunt (random with taunt_1) | I taught the world to speak. Not one of them ever said thank you. |
| `morala_death` | dying | The groves... fall silent... at last... no more words... |

## 4. Irlanda, Goddess of Judgement (wave 20)

Voice folder `Sound\Voice\Zenderal - Fog Wood.esp\VT_Female_Keeper\` (female voice; the face is Enderal's own).

| Recording | When | Line |
|---|---|---|
| `irlanda_arrive` | as the fog takes their shape (scripted, 1.5 s after they appear) | Irlanda, who weighed every deed on Vyn and found most of them wanting. The fog has called the court to order. You stand accused. Begin. |
| `irlanda_wounded` | at half Health (scripted, once) | You strike a judge? The court does not adjourn. Every sin is written. |
| `irlanda_attack_1` | on an attack (random with attack_2) | Judgement! |
| `irlanda_attack_2` | on an attack (random with attack_1) | Confess! |
| `irlanda_power` | on a power attack | Be bound! |
| `irlanda_taunt_1` | a taunt (random with taunt_2) | You heal, you flee, you hide behind sorcery. I see every sin, and I answer each in kind. |
| `irlanda_taunt_2` | a taunt (random with taunt_1) | Change your ways, mortal, or the chains find you again. |
| `irlanda_death` | dying | The verdict... was mine to give... not yours... the scales... fall... |

## 5. Saldrin, God of Knowledge and Progress (wave 25)

Voice folder `Sound\Voice\Zenderal - Fog Wood.esp\VT_Male_MyradWarden\` (male voice; the face is Enderal's own).

| Recording | When | Line |
|---|---|---|
| `saldrin_arrive` | as the fog takes their shape (scripted, 1.5 s after they appear) | Which of us do you see? I am Saldrin. I gave Vyn its knowledge and its engines, and the fog shows me everything you were. Let us see what it can show you. |
| `saldrin_wounded` | at half Health (scripted, once) | You found the true one. Then I will show you the ones you killed. |
| `saldrin_attack_1` | on an attack (random with attack_2) | Here! No, here. |
| `saldrin_attack_2` | on an attack (random with attack_1) | Look again. |
| `saldrin_power` | on a power attack | Nothing you see is real! |
| `saldrin_taunt_1` | a taunt (random with taunt_2) | Your old enemies walk in this fog. I only remind them of your face. |
| `saldrin_taunt_2` | a taunt (random with taunt_1) | Listen, not look. The fog lies to the eye before it lies to the ear. |
| `saldrin_death` | dying | No illusion... this one... is true... I know... nothing... |

## 6. Erodan, God of the Old Rites (wave 30)

Voice folder `Sound\Voice\Zenderal - Fog Wood.esp\VT_Male_Nehrimese_Officer01\` (male voice; the face is Enderal's own).

| Recording | When | Line |
|---|---|---|
| `erodan_arrive` | as the fog takes their shape (scripted, 1.5 s after they appear) | Erodan. Wisdom, they called me, and the old rites. Then Nehrim rose and burned the temples, and I learned the last rite there is. The fog doesn't bind me... it can barely hold me. |
| `erodan_wounded` | at half Health (scripted, once) | It's slipping... the fire wants out. Good. Let it. |
| `erodan_attack_1` | on an attack (random with attack_2) | Burn with me! |
| `erodan_attack_2` | on an attack (random with attack_1) | Behind you. |
| `erodan_power` | on a power attack | Everything breaks! |
| `erodan_taunt_1` | a taunt (random with taunt_2) | Stay close. When I lose my grip, I'd hate to burn alone. |
| `erodan_taunt_2` | a taunt (random with taunt_1) | Wisdom is knowing it all ends in fire. The old rites only chose the hour. |
| `erodan_death` | dying | Finally... quiet... tell Nehrim... its old god... laughed... |

## 7. Malphas, Guardian of the Gods (wave 35)

Voice folder `Sound\Voice\Zenderal - Fog Wood.esp\VT_Male_Priest\` (male voice; the face is Enderal's own).

| Recording | When | Line |
|---|---|---|
| `malphas_arrive` | as the fog takes their shape (scripted, 1.5 s after they appear) | I am Malphas. Guardian of the gods, founder of the Order, the one they still pray to. They never told them I was dead. The fog did. Come, Prophet... or whatever you are. Let a dead god stand guard one more time. |
| `malphas_wounded` | at half Health (scripted, once) | My pillars... bless me! I will not fall while one of them stands! |
| `malphas_attack_1` | on an attack (random with attack_2) | Sacred duty! |
| `malphas_attack_2` | on an attack (random with attack_1) | Back, heretic! |
| `malphas_power` | on a power attack | By the Light! |
| `malphas_taunt_1` | a taunt (random with taunt_2) | Step back from me and I grow stronger. Faith is like that. Come closer and prove yours. |
| `malphas_taunt_2` | a taunt (random with taunt_1) | Break the pillars if you dare. Each one is a prayer, and prayers are all I have left. |
| `malphas_death` | dying | Tell the Order... their god... was never there... only the fog... and the dark... |
