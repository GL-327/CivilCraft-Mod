package com.civilcraft.items.content;

import com.civilcraft.items.Ability;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Look;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Recipe;
import com.civilcraft.items.Source;
import com.civilcraft.items.Trigger;
import com.civilcraft.world.labs.Finder;
import com.civilcraft.world.labs.Parts;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * What a doorway is rebuilt with that the tunnel wreckage does not already give: whole ring segments, cable, a generator and the
 * desk, and the finder that points to the labs. Ring Plating, Aperture Leaf and Coolant Line go in as they are.
 */
final class LabKit {
	private LabKit() {
	}

	static void register() {
		part(Parts.SEGMENT, "Ring Segment", Rarity.EPIC, Items.RAW_IRON, 55_000,
			"&7One piece of a ring, bolted up from plating.", "&7It only fits the gap it was cut for.", "", "&eRight click by a ring with a gap");
		Costs.of(Recipe.shapeless(Parts.SEGMENT, 1), "ring_plating", 4, "enchanted_iron", 8, "minecraft:copper_block", 4).register();
		part(Parts.CABLE, "Ring Cable", Rarity.UNCOMMON, Items.LEAD, 1_500,
			"&7A drum of heavy cable for the run from a desk to its ring.", "", "&eRight click by a doorway to lay " + Parts.CABLE_PER + " lengths");
		Costs.of(Recipe.shapeless(Parts.CABLE, 1), "minecraft:copper_ingot", 16, "minecraft:redstone", 24, "minecraft:black_wool", 2).register();
		part(Parts.GENERATOR, "Ring Generator", Rarity.EPIC, Items.HEART_OF_THE_SEA, 45_000,
			"&7Small, loud and still full of something.", "&7It goes on the bed beside a ring.", "", "&eRight click by a doorway to fit it");
		Costs.of(Recipe.shapeless(Parts.GENERATOR, 1), "enchanted_iron", 16, "enchanted_redstone", 8, "enchanted_coal", 16, "coolant_line", 2).register();
		part(Parts.DESK, "Computer Desk", Rarity.LEGENDARY, Items.ECHO_SHARD, 120_000,
			"&7It lists what is on your file and sets a ring for one of them.", "&7Bolt it down where a ring can stand in front of it,",
			"&7or on the empty spot in a lab.", "", "&eRight click a block to put it down");
		Costs.of(Recipe.shapeless(Parts.DESK, 1), "enchanted_redstone", 16, "minecraft:glass_pane", 8, "minecraft:polished_deepslate", 16, Parts.CABLE, 2,
			"aperture_leaf", 1).register();
		CustomItem.of(Finder.ID, "Lab Finder", ItemKind.CONSUMABLE, Rarity.RARE)
			.look(Look.of(Items.ENDER_EYE).model("flat/" + Finder.ID).glint())
			.ability(Ability.of("Point", Trigger.RIGHT_CLICK, "Flies a short way toward the nearest lab or open doorway in the first copy, then drops or breaks. Uses one.", Finder::use).cooldown(2))
			.lore("&7It knows where the rings were kept. It wants to go back.")
			.tier(1).source(Source.CRAFTED).sell(2_000).register();
		Costs.of(Recipe.shapeless(Finder.ID, 2), "minecraft:ender_eye", 2, "minecraft:redstone", 8, "minecraft:copper_ingot", 8).register();
		ItemTags.file("Tunnel machine | Recovered from the ring", Parts.SEGMENT, Parts.CABLE, Parts.GENERATOR, Parts.DESK, Finder.ID);
	}

	private static void part(String id, String name, Rarity rarity, Item base, long sell, String... lore) {
		CustomItem.of(id, name, ItemKind.MATERIAL, rarity).look(Look.of(base).model("flat/" + id)).lore(lore).source(Source.CRAFTED).sell(sell).register();
	}
}
