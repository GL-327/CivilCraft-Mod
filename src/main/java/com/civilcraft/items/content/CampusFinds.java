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
import com.civilcraft.items.ability.campus.Campus;
import java.util.function.Predicate;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * One find for each large building of a lab city, from the office to the control tower. It lies in the chests there ({@code SiteLoot}), mostly
 * in the one that is hardest to get to, and is neither made nor sold anywhere. What they do is in {@code items/ability/campus}.
 */
final class CampusFinds {
	private CampusFinds() {
	}

	static void register() {
		Campus.init();
		desks();
		works();
		ItemTags.file("Signed out on campus | One of each", Campus.ALL.toArray(String[]::new));
	}

	private static CustomItem find(String id, String name, Rarity rarity, int tier, Item base, long sell, String... lore) {
		return CustomItem.of(id, name, ItemKind.CONSUMABLE, rarity).look(Look.of(base).model(id)).stack(1).lore(lore).tier(tier).source(Source.EVENT).sell(sell);
	}

	private static Ability use(String name, String text, Predicate<AbilityUse> handler) {
		return Ability.of(name, Trigger.RIGHT_CLICK, text, handler);
	}

	private static Ability carried(String name, String text) {
		return Ability.of(name, Trigger.PASSIVE, text, Campus::carried);
	}

	private static void desks() {
		find(Campus.CARBON, "Carbon Paper", Rarity.LEGENDARY, 4, Items.PAPER, 14_000,
			"&7The office copied whatever it was given.", "&7Somebody gave it the office.")
			.ability(use("Copy", "Click two corners of something that was built, up to 12 blocks each way. Click again and a faint copy stands there that only you see. Click its blocks and they go up out of your own bag, eight at a time.",
				Campus::copy))
			.ability(Ability.of("Put Away", Trigger.SNEAK_RIGHT_CLICK, "Puts the faint copy away. Once more and the sheet is clean.", Campus::cleanSheet))
			.register();
		find(Campus.SLIPPERS, "Night Slippers", Rarity.EPIC, 3, Items.LEATHER, 7_500,
			"&7Worn thin on the way to the kitchen and back.", "&7Nobody on the corridor ever woke up.")
			.ability(carried("On Tiptoe", "While you carry them nobody hears you walk. Sculk stays quiet, what hunts notices you from half as far and a copy takes longer to find you."))
			.register();
		find(Campus.TRAY, "Canteen Tray", Rarity.EPIC, 3, Items.IRON_INGOT, 7_000,
			"&7NOT TO BE TAKEN OUTSIDE. Eleven of them are missing.", "&7There is a very good hill behind the canteen.")
			.ability(use("Down the Hill", "Sit on it and slide. It gathers speed downhill and hardly slows down on snow and ice. It turns where you look. Sneak to get off.", Campus::slide).cooldown(3))
			.register();
		find(Campus.LISTENS, "Stethoscope", Rarity.RARE, 2, Items.LEAD, 4_000,
			"&7The last line in the log says the wall is breathing normally.", "&7It was the last line because they stopped asking.")
			.ability(use("Listen", "Put it to a wall. It tells how thick the wall is, how large the hollow behind it is and what lives, runs or creaks in there.", Campus::listen).cooldown(2))
			.register();
		find(Campus.RECORDER, "Chart Recorder", Rarity.EPIC, 3, Items.CLOCK, 7_000,
			"&7It drew one straight line from the day they left.", "&7Then you picked it up.")
			.ability(use("The Way Back", "It writes down where you walk while you carry it. Click to see your way back drawn on the ground, without the circles you went round in. Click again to stop.", Campus::wayBack))
			.register();
	}

	private static void works() {
		find(Campus.SCREWDRIVER, "Left Handed Screwdriver", Rarity.RARE, 2, Items.STICK, 4_500,
			"&7Everybody new is sent to fetch one.", "&7Somebody came back with it.")
			.ability(use("Quarter Turn", "Turns a block that already stands: stairs, logs, chests, furnaces, pistons and signs. Only where you may build.", Campus::turn))
			.ability(Ability.of("Turn It Over", Trigger.SNEAK_RIGHT_CLICK, "Stands it on its head or on its end.", Campus::turnOver))
			.register();
		find(Campus.WEIGHT, "Long Weight", Rarity.RARE, 2, Items.IRON_NUGGET, 4_500,
			"&7Go to the store and ask them for a long weight.", "&7He is still standing there.")
			.ability(carried("Sink", "Hold it in your other hand. In water you go to the bottom and walk and dig there almost as you do on land. Nothing knocks you back. Jump to get up again."))
			.register();
		find(Campus.TORCH, "Wind Up Torch", Rarity.EPIC, 3, Items.COPPER_INGOT, 8_000,
			"&7It was kept for finding the generator when the generator was off.", "&7There is a second one for finding this.")
			.ability(carried("By Hand", "Hold it in either hand. It lights up everything round you and throws a beam where you look, under water too. It keeps no creature away."))
			.register();
		find(Campus.CART, "Cart Key", Rarity.LEGENDARY, 4, Items.TRIAL_KEY, 16_000,
			"&7The tag says CART 4. The yard has three.", "&7It starts every time.")
			.ability(use("Call a Cart", "A site cart rolls up under you. Forward drives where you look, back brakes and jump honks. It is quick on a road, climbs a block and seats one more. The battery lasts five minutes.",
				Campus::drive).cooldown(20))
			.register();
		find(Campus.CAN, "Leaky Can", Rarity.RARE, 2, Items.BUCKET, 4_000,
			"&7DO NOT OVER WATER. The roof has been open for years.", "&7The plants stopped reading the sign.")
			.ability(use("Water", "Waters five by five blocks. The ground stays wet, what grows there gets on a little and fires go out. Click any water to fill it.", Campus::water).cooldown(3))
			.register();
	}
}
