package com.civilcraft.items.content;

import com.civilcraft.fishing.Fish;
import com.civilcraft.fishing.FishCatalog;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.fishing.Shoals;
import com.civilcraft.fishing.Tackle;
import com.civilcraft.items.Ability;
import com.civilcraft.items.Trigger;
import com.civilcraft.stats.Stat;
import com.civilcraft.items.Look;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Recipe;
import com.civilcraft.items.Source;
import java.util.List;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * Everything the angling work adds: the fish that have an item of their own, then the tackle, rods and traps in later pieces.
 * The fish are never bought or sold by the stores. They are priced by length and mass, which only the site kitchens can read.
 */
final class AnglingGear {
	private AnglingGear() {
	}

	static void register() {
		fish();
		tackle();
		rods();
		traps();
	}

	private static void traps() {
		CustomItem.of("reed_trap", "Reed Trap", ItemKind.STATION, Rarity.COMMON).look(Look.of(Items.STICK).model("flat/reed_trap"))
			.lore("&7Set it in two blocks of water. It fills a fish every 20 minutes and holds 12. Plain catches only.").source(Source.CRAFTED).register();
		Costs.of(Recipe.shapeless("reed_trap", 1), "minecraft:bamboo", 12, "minecraft:string", 4).gate("collection", "cod:2").register();
		CustomItem.of("wire_trap", "Wire Trap", ItemKind.STATION, Rarity.UNCOMMON).look(Look.of(Items.IRON_NUGGET).model("flat/wire_trap"))
			.lore("&7It fills a fish every 12 minutes and holds 24. It takes the rarer kinds as well. Four traps at most.").source(Source.CRAFTED).register();
		Costs.of(Recipe.shapeless("wire_trap", 1), "reed_trap", 1, "enchanted_iron", 2, "minecraft:string", 8).gate("collection", "cod:3").register();
		ItemTags.file("Outstation equipment | Automated unit", "reed_trap", "wire_trap");
	}

	private static void rods() {
		CustomItem.of("fathom_rod", "Fathom Rod", ItemKind.FISHING_ROD, Rarity.EPIC)
			.look(Look.of(Items.FISHING_ROD).tint(0x1E6FA8).glint())
			.stats(Stat.FISHING_SPEED, 80, Stat.SEA_CREATURE_CHANCE, 8, Stat.DAMAGE, 220, Stat.STRENGTH, 70)
			.ability(Ability.of("Sound the Deep", Trigger.SNEAK_RIGHT_CLICK, "Pings the water for 128 blocks. Every shoal in reach is lit with a pillar of light and named with its distance and heading.", Shoals::sound).mana(40).cooldown(20))
			.lore("&7The reel clicks when something is down there.")
			.tier(3).source(Source.CRAFTED).sell(90_000).register();
		Costs.of(Recipe.shapeless("fathom_rod", 1), "tidecaller_rod", 1, "tuna", 2, "brine_scale", 96, "abyssal_ink", 1).gate("collection", "brine_scale:6").register();
		ItemTags.file("Contractor issue | Fisheries detail", "fathom_rod");
	}

	/** What goes in a part's recipe, as id and total pairs, and the collection that opens it. */
	private static final java.util.Map<String, Object[]> MAKE = new java.util.LinkedHashMap<>();
	private static final java.util.Map<String, String> GATE = new java.util.HashMap<>();
	private static final java.util.Map<String, Integer> BATCH = new java.util.HashMap<>();

	static {
		make("barbed_hook", "cod:1", 1, "minecraft:iron_nugget", 6, "minecraft:flint", 2);
		make("long_shank_hook", "cod:2", 1, "minecraft:iron_ingot", 2, "minecraft:string", 2);
		make("treble_hook", "cod:3", 1, "barbed_hook", 3, "enchanted_string", 1);
		make("gaff_hook", "brine_scale:3", 1, "long_shank_hook", 1, "enchanted_iron", 2, "brine_scale", 16);
		make("fine_line", "cod:1", 1, "minecraft:string", 8);
		make("braided_line", "cod:3", 1, "fine_line", 1, "enchanted_string", 2);
		make("cord_line", "brine_scale:3", 1, "braided_line", 1, "enchanted_string", 8, "brine_scale", 24);
		make("bright_float", "cod:1", 1, "minecraft:feather", 2, "minecraft:red_dye", 1);
		make("glow_float", "cod:2", 1, "bright_float", 1, "minecraft:glow_ink_sac", 2);
		make("quill_float", "cod:2", 1, "minecraft:feather", 4, "minecraft:bamboo", 2);
		make("humming_float", "salmon:3", 1, "quill_float", 1, "static_trout", 2);
		make("lead_sinker", "cod:1", 1, "minecraft:iron_nugget", 8);
		make("flat_sinker", "cod:2", 1, "lead_sinker", 1, "minecraft:flint", 2);
		make("trench_weight", "brine_scale:3", 1, "lead_sinker", 2, "minecraft:copper_ingot", 4, "brine_scale", 16);
		make("worm_bait", "cod:1", 8, "minecraft:wheat_seeds", 4, "minecraft:dirt", 2);
		make("cut_bait", "cod:2", 8, "herring", 2, "minecraft:bone_meal", 1);
		make("crab_paste", "cod:2", 8, "rock_crab", 2, "minecraft:clay_ball", 1);
		make("glow_grub", "salmon:3", 8, "gleamfin", 1, "minecraft:glow_berries", 2);
		make("static_lure", "salmon:3", 6, "static_trout", 1, "minecraft:copper_ingot", 1);
		make("chum", "cod:2", 8, "carp", 1, "river_minnow", 2, "minecraft:bone_meal", 2);
	}


	private static final java.util.Map<String, String> LORE = java.util.Map.ofEntries(
		java.util.Map.entry("barbed_hook", "Filed by hand. The barb faces the right way, mostly."),
		java.util.Map.entry("long_shank_hook", "Made for fish that swallow what they bite."),
		java.util.Map.entry("treble_hook", "Three hooks and one opinion."),
		java.util.Map.entry("gaff_hook", "Made for something that fights. It has been used on something that did."),
		java.util.Map.entry("fine_line", "Thin enough to lose in your own hand."),
		java.util.Map.entry("braided_line", "Eight strands and no knots."),
		java.util.Map.entry("cord_line", "Rope, by another name."),
		java.util.Map.entry("bright_float", "Red and white, so you can see it from the bank."),
		java.util.Map.entry("glow_float", "It carries a light, and the fish come up to look."),
		java.util.Map.entry("quill_float", "Weighs nothing. Rain does not move it."),
		java.util.Map.entry("humming_float", "Hold it near your ear. It is humming something."),
		java.util.Map.entry("lead_sinker", "A grey bead that drags the hook down."),
		java.util.Map.entry("flat_sinker", "It sits on the bottom and does not roll."),
		java.util.Map.entry("trench_weight", "Heavy enough that the line goes straight down."),
		java.util.Map.entry("worm_bait", "A handful, in the dirt it came from."),
		java.util.Map.entry("cut_bait", "Fish, cut up for other fish."),
		java.util.Map.entry("crab_paste", "Smells like the harbour at noon."),
		java.util.Map.entry("glow_grub", "It lights up when it is nervous."),
		java.util.Map.entry("static_lure", "It clicks. The fish that bite it are not sure why."),
		java.util.Map.entry("chum", "You will want to stand upwind."));

	private static void make(String id, String gate, int count, Object... cost) {
		MAKE.put(id, cost);
		GATE.put(id, gate);
		BATCH.put(id, count);
	}

	private static void tackle() {
		for (Tackle.Part part : Tackle.all()) {
			CustomItem.of(part.id, part.name, ItemKind.MATERIAL, part.slot == Tackle.Slot.BAIT ? Rarity.COMMON : part.level >= 15 ? Rarity.RARE : part.level >= 5 ? Rarity.UNCOMMON : Rarity.COMMON)
				.look(Look.of(part.slot == Tackle.Slot.BAIT ? Items.ROTTEN_FLESH : part.slot == Tackle.Slot.HOOK ? Items.IRON_NUGGET : part.slot == Tackle.Slot.LINE ? Items.LEAD : Items.FEATHER).model("flat/" + part.id))
				.lore("&7" + LORE.get(part.id))
				.source(Source.CRAFTED).register();
			Costs.of(Recipe.shapeless(part.id, BATCH.get(part.id)), MAKE.get(part.id)).gate("collection", GATE.get(part.id)).register();
		}
		ItemTags.file("Improvised kit | Made on site", Tackle.all().stream().map(part -> part.id).toArray(String[]::new));
	}

	private static void fish() {
		List<Fish> custom = FishCatalog.custom();
		for (Fish fish : custom) {
			CustomItem.of(fish.id, fish.name, ItemKind.MATERIAL, fish.rarity)
				.look(Look.of(base(fish)).model("flat/" + fish.id))
				.lore("&7" + fish.lore)
				.source(Source.FISHING).register();
		}
		ItemTags.file("Fisheries catch | Weigh before sale", custom.stream().map(f -> f.id).toArray(String[]::new));
	}

	private static Item base(Fish fish) {
		return switch (fish.group) {
			case SHELL -> Items.NAUTILUS_SHELL;
			case GLOW -> Items.GLOW_INK_SAC;
			case HUNTER -> Items.SALMON;
			case ODD -> Items.PUFFERFISH;
			default -> Items.COD;
		};
	}
}
