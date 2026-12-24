package com.civilcraft.items.content;

import com.civilcraft.items.Ability;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Look;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Source;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.finds.Finds;
import java.util.function.Predicate;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * One find for each kind of place in the server world, from the lighthouse a day from the sea to the labs. It lies in the chests there
 * ({@code SiteLoot}) and is neither made nor sold anywhere, so a place that has been seen once is still worth a visit. They are things to
 * use: for getting about, for building, for a farm and for moving house. What they do is in {@code items/ability/finds}.
 */
final class SiteFinds {
	private SiteFinds() {
	}

	static void register() {
		Finds.init();
		ways();
		farm();
		works();
		watch();
		ItemTags.file("Recovered on site | One of each", Finds.ALL.toArray(String[]::new));
	}

	private static CustomItem find(String id, String name, Rarity rarity, int tier, Item base, long sell, String... lore) {
		return CustomItem.of(id, name, ItemKind.CONSUMABLE, rarity).look(Look.of(base).model(id)).stack(1).lore(lore).tier(tier).source(Source.EVENT).sell(sell);
	}

	private static Ability use(String name, String text, Predicate<AbilityUse> handler) {
		return Ability.of(name, Trigger.RIGHT_CLICK, text, handler);
	}

	private static void ways() {
		find(Finds.SPAN, "Spare Span", Rarity.EPIC, 3, Items.STICK, 6_000,
			"&7The bridge it was left over from crosses nothing.", "&7It has been kept in very good repair.")
			.ability(use("Lay", "Lays a bridge three wide and up to 24 long the way you look. It is taken up again after 30s.", Finds::span).mana(30).cooldown(12))
			.register();
		find(Finds.STEP, "The Last Step", Rarity.EPIC, 3, Items.BRICK, 7_000,
			"&7The stair stops in the air. The plans have three more steps.", "&7Here they are.")
			.ability(use("One More", "In the air a stair comes under your foot and you step up and on. There are three before you have to land.", Finds::stepUp).mana(12))
			.register();
		find(Finds.CUP, "Cup from the Well", Rarity.EPIC, 3, Items.BOWL, 6_500,
			"&7The well stands on its own above the field, and it is full.", "&7Nobody has told the water how wells work.")
			.ability(use("Stand Up", "Pour it out and the water stands 16 blocks high for 20s. It carries up whoever steps in and nobody who falls into it is hurt. Sneak to sink.",
				Finds::pour).mana(40).cooldown(25))
			.register();
		find(Finds.KEYS, "Night Porter's Keys", Rarity.RARE, 2, Items.TRIAL_KEY, 3_000,
			"&7Forty keys. One of them is for the coffee room.", "&7The night shift was never told that nobody was coming.")
			.ability(use("Let Yourself In", "Opens and shuts iron doors and iron trapdoors by hand.", Finds::letIn))
			.register();
	}

	private static void farm() {
		find(Finds.TWIN, "Twin Bell", Rarity.RARE, 2, Items.GOLD_NUGGET, 4_000,
			"&7There was one barn and one cow in it.", "&7Ring it once and it is heard twice.")
			.ability(Ability.of("Two of Them", Trigger.PASSIVE, "While you carry it, two animals you feed have two young. It works from anywhere in your bag.", Finds::carried))
			.register();
		find(Finds.JAR, "Jar with Air Holes", Rarity.RARE, 2, Items.GLASS_BOTTLE, 4_000,
			"&7The card asks for one of each, preserved.", "&7Whoever filed this one had made holes in the lid.")
			.ability(use("Take Along", "Click an animal or a villager and it goes in the jar. Click the ground and it comes out as it was. Nothing hostile and nobody else's.", Finds::jar))
			.register();
		find(Finds.NOTICE, "Closure Notice", Rarity.RARE, 2, Items.PAPER, 4_500,
			"&7CLOSED UNTIL FURTHER NOTICE. There was never a further notice.", "&7They read it and go round.")
			.ability(use("Closed", "Put it up and nothing hostile comes up within 32 blocks for 20 minutes. You can have one up. Click beside it to take it down.", Finds::post).cooldown(5))
			.register();
		find(Finds.SCALES, "Honest Scales", Rarity.RARE, 2, Items.GOLD_INGOT, 3_500,
			"&7The copy of the cottage came up light on scales like these.", "&7The records say rounding. The scales have not changed their mind.")
			.ability(use("Weigh", "Click a chest and it tells what the stores would give you for what is inside. Click the air and it weighs your bag.", Finds::weigh).cooldown(1))
			.register();
	}

	private static void works() {
		find(Finds.STRAP, "This Way Up", Rarity.EPIC, 3, Items.LEATHER, 8_000,
			"&7A lift for two people. It says so on the strap.", "&7The second one was never delivered.")
			.ability(use("Lift", "Click a chest, a barrel or a furnace to take it up with everything in it. Click again to set it down. Only where you may build.", Finds::lift))
			.register();
		find(Finds.TWINE, "Surveyor's Twine", Rarity.UNCOMMON, 1, Items.LEAD, 1_500,
			"&7They measured the same field every morning and it was never the same field.", "&7There was nothing wrong with the twine.")
			.ability(use("Peg", "Click two blocks. For a minute you see the box between them strung out in twine, with its sides and how many blocks are in it.", Finds::peg))
			.register();
		find(Finds.STAMP, "Proof Stamp", Rarity.UNCOMMON, 1, Items.FLINT, 1_500,
			"&7The first house came out well. By the third there was no ink left.", "&7All of it had gone into this.")
			.ability(use("Print", "Click a sign to take its words. Click any other sign to print them there, as often as you like.", Finds::stamp))
			.ability(Ability.of("Wash", Trigger.SNEAK_RIGHT_CLICK, "Cleans the stamp so that it can take the words of another sign.", Finds::washStamp))
			.register();
		find(Finds.LIGHT, "Pocket of Light", Rarity.EPIC, 3, Items.GLOWSTONE_DUST, 7_500,
			"&7The ring went dark. The rim of it had other ideas.", "&7It pours, a little at a time.")
			.ability(use("Leave a Light", "Click a block to leave a light there that nobody can see. Click it again to take it back. You see them while you hold this.", Finds::leaveLight).mana(5))
			.ability(Ability.of("Take One Back", Trigger.SNEAK_RIGHT_CLICK, "Takes back the light nearest to where you look.", Finds::takeLight))
			.register();
		find(Finds.HAND, "The Spare Hand", Rarity.EPIC, 3, Items.BONE, 7_000,
			"&7They made one more than was needed. It happens.", "&7It is warm and it means well.")
			.ability(Ability.of("Lend a Hand", Trigger.PASSIVE, "Hold it in your other hand and you reach blocks from 2 further away.", Finds::carried))
			.register();
	}

	private static void watch() {
		find(Finds.WICK, "Keeper's Wick", Rarity.EPIC, 3, Items.BLAZE_POWDER, 7_000,
			"&7The lighthouse stands a long way from any water.", "&7Somebody trims the wick all the same.")
			.ability(use("Light the Lamp", "Two beams turn round you for 12s. Every hostile creature they pass within 48 blocks shows through walls until they come round again.", Finds::lightLamp)
				.mana(40).cooldown(25))
			.register();
		find(Finds.STOP, "The Doorstop", Rarity.EPIC, 4, Items.STICK, 9_000,
			"&7Division 13 held a door with it for years.", "&7The path goes round the left side.")
			.ability(use("Hold the Door", "Kicks the wedge into the ground. For 6s no creature gets past a line 9 blocks wide in front of you. A boss is through after 1s.", Finds::hold)
				.mana(50).cooldown(22))
			.register();
		find(Finds.CARD, "Range Card", Rarity.RARE, 2, Items.PAPER, 4_000,
			"&7Every distance from the hole is on it, in a steady hand.", "&7The last line only says close.")
			.ability(Ability.of("Known Distance", Trigger.PASSIVE, "Hold it in your other hand and draw a bow. You see the way the arrow will go and where it lands.", Finds::carried))
			.register();
	}
}
