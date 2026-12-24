package com.civilcraft.items.content;

import static com.civilcraft.stats.Stat.DAMAGE;
import static com.civilcraft.stats.Stat.INTELLIGENCE;

import com.civilcraft.fishing.Tines;
import com.civilcraft.items.Ability;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Look;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Recipe;
import com.civilcraft.items.Source;
import com.civilcraft.items.Station;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.items.ability.trident.Headlong;
import com.civilcraft.items.ability.trident.SeaLegs;
import com.civilcraft.skills.Skill;
import net.minecraft.world.item.Items;

/**
 * Poseidon's Trident. A harbour statue lost it when the harbour was copied, and its three tines have to be fished up from three
 * waters. It is an angler's weapon: it reads the Fishing level and nothing else a fighter works on.
 */
final class TridentGear {
	/** What each Fishing level adds to a blow, as a share of the base. */
	private static final double PER_LEVEL = 0.25;

	private TridentGear() {
	}

	static void register() {
		Headlong.init();
		tine(Tines.SALT, "Salt Tine", "&7Deep sea, after dark. It is green all the way through.");
		tine(Tines.STORM, "Storm Tine", "&7Any open water while it thunders. It is warm to hold.");
		tine(Tines.FAR, "Far Tine", "&7The water of any copy. It was cast for a harbour that is not there.");

		CustomItem.of(Headlong.TRIDENT, "Poseidon's Trident", ItemKind.SPEAR, Rarity.MYTHIC)
			.look(Look.of(Items.TRIDENT).model(Headlong.TRIDENT))
			.channelled()
			.scalesWith(Skill.FISHING, PER_LEVEL)
			.stats(DAMAGE, 520, INTELLIGENCE, 250)
			.ability(Ability.of("Old Hand", Trigger.PASSIVE, "Strength and crits do nothing here. Each Fishing level adds " + Math.round(PER_LEVEL * 100) + "% damage instead.", Gear::onEvents))
			.ability(Ability.of("Sea Legs", Trigger.PASSIVE, "You never run out of air while it is in your hand and you see clearly under water.", SeaLegs::breathe))
			.ability(Ability.of("Headlong", Trigger.RIGHT_CLICK, "Hold to be carried the way you were looking, faster the longer you hold. You cannot turn. The mana it takes doubles every second, "
				+ "or slower in water and rain. It strikes everyone you pass and the landing hits hardest at full speed.", Headlong::start))
			.ability(Ability.of("Whirlpool", Trigger.SNEAK_RIGHT_CLICK, "Opens a whirlpool where you look, up to 24 blocks off. It drags enemies in for 3s, then throws them up for 3x damage.", SeaLegs::whirlpool).mana(140).cooldown(16))
			.lore("&7The statue at the end of the harbour wall came through with empty hands.", "&7One of the tines is not its own.")
			.tier(5).source(Source.CRAFTED).sell(6_000_000).register();
		Costs.of(Recipe.shapeless(Headlong.TRIDENT, 1), Tines.SALT, 1, Tines.STORM, 1, Tines.FAR, 1, "fourth_tine", 1, "minecraft:conduit", 1, "abyssal_ink", 4, "brine_scale", 192)
			.station(Station.ALTAR).gate("collection", "brine_scale:6").register();
		ItemTags.file("Harbour statue | Never signed for", Headlong.TRIDENT, Tines.SALT, Tines.STORM, Tines.FAR);
	}

	private static void tine(String id, String name, String lore) {
		CustomItem.of(id, name, ItemKind.MATERIAL, Rarity.LEGENDARY).look(Look.of(Items.PRISMARINE_SHARD).model("flat/" + id)).stack(16)
			.lore(lore).source(Source.FISHING).register();
	}
}
