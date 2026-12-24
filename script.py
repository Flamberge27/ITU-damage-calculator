from itu_classes import *
from primordial_data_classes import Primordial
import sys

sys.stdout.reconfigure(encoding='utf-8')

# Simple damage
# - No rerolls
# - Maximize damage (do not use hopes to protect Fire pool)
def getSimpleDamage(dice_pool_dict, dice_combination, kratos_pool):
	damage_dict = {}
	dicePool = dice_pool_dict[dice_combination]

	for symbol_pool, mult in dicePool.combo_mults.items():

		damage_total = symbol_pool[0]
		breaks = kratos_pool.breaks
		fires = kratos_pool.fires
		hopes = kratos_pool.hopes
		potential = symbol_pool[1]
		dots = symbol_pool[2]

		# use breaks first
		converted = min(breaks, potential)
		damage_total += converted
		breaks -= converted
		potential -= converted

		# use hopes on dots
		converted = min(hopes, dots)
		damage_total += converted
		hopes -= converted
		dots -= converted #technically no longer necessary to keep track of this

		# use remaining hopes and fires
		converted = min(hopes, potential)
		damage_total += converted
		hopes -= converted
		potential -= converted
		converted = min(fires, potential)
		damage_total += converted
		fires -= converted
		potential -= converted

		if damage_total not in damage_dict:
			damage_dict[damage_total] = 0
		damage_dict[damage_total] += mult

	return damage_dict

def SimpleDamageText(dicePool, damage_dict, kratos_pool):
	final = "If you roll " + dicePool.DiceText() + ", and your Kratos table is"

	# conditional leading newline. "your Kratos table is empty" does not need a newline
	if not kratos_pool.isEmpty():
		final += "\n  "
	final += kratos_pool.PoolText() + "\nThen you have:\n"
	for damage, mult in sorted(damage_dict.items()):
		perc_str = str(round(mult * 100 / dicePool.total_mult, 1)) + "%"
		# left-pad single-digit percents
		if mult / dicePool.total_mult < 0.1:
			perc_str = " " + perc_str
		dmg_str = str(damage) + chr(int('3031', 16)) + " total"
		if damage < 10:
			dmg_str = " " + dmg_str
		final += " > " + perc_str + " of\t" + dmg_str + "\n"
	return final

# Intermediate step - collapses a damage distribution (e.g. from getSimpleDamage) to a success expectation value
def collapseDamageToSuccess(damage_dict, card, crit = False, wep = None):
	total_mult = 0
	total_value = 0

	for damage, mult in damage_dict.items():
		total_value += mult * card.damageResult(damage, crit, wep)
		total_mult += mult

	return total_value / total_mult

"""
TODO Development Plan:
X  Given damage dict and BP CARD, calculate success chance (relatively quick; collapse damage distribution to 0-1)
2. Given initial rolls, BP CARD, # of rerolls, calculate best rerolls and full success chance (IRL: after drawing BP card)
2. Given initial rolls, BP deck, # of rerolls, calculate best rerolls and full success chance (intermediate step, for other calcs)
3. Given initial dice pool, BP deck, # of rerolls, calculate success chance (IRL: after fate rerolls, before drawing BP)
4. Given weapon stats, BP deck, # of rerolls, calculate success chance by Fate rerolls (IRL: before fate rerolls)
5. Calculate different opening/break distributions (2D table?)
"""

dice_pool_dict = {}
dice_tuple = (3, 2, 0)

testDicePool = DiePool(dice_tuple, dice_pool_dict, ignore_dots=True)

print(testDicePool.SymbolMultiplicityText())

testKratosPool = KratosPool(brk = 4)

damage_dict = getSimpleDamage(dice_pool_dict, dice_tuple, testKratosPool)

print(SimpleDamageText(testDicePool, damage_dict, testKratosPool))

print("Against Hekaton's BP 3s:")
hekky = Primordial(name = "Hekaton")
success_fmt = "{}: {:.00%}"

for card in hekky.BPs:
	if card.BPlevel == 3:
		formatted = success_fmt.format(card.name, collapseDamageToSuccess(damage_dict, card))
		print(formatted)
		#print(card.name + ": " + str(card.AT_base) + " || " + str(card.result_ratings['F']) + " / " + str(card.result_ratings['W']) + " / " + str(card.result_ratings['C']))
		#print()

"""
Kratos Tokens:
	Breaks: Potential -> Power
	Fire: Potential -> Power, use last
	Hope: Dot / Potential > Power
	
	Black: Reroll, +1 Break on this die next roll
	Closing: 1 Precision, 1 reroll
	Openings: +1 Precision

	Diversion: Ignore Fail

	Rouse: +1 Rage

#"""

"""
Relevant keywords (always):
- Attack reroll
- Clutch
- Deadly
- Power Reroll
- Sacrifice
- Spiral
- Spotlight
- Startup
- Taint

Relevant keywords (eventual):
- Armor-Piercing
- Commit
- Heartseeker
- Harpooned
- Precise
#"""