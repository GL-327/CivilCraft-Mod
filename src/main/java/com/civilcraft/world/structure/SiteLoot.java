package com.civilcraft.world.structure;

import com.civilcraft.mobs.Loot;
import com.civilcraft.mobs.Loot.Drop;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Container;
import net.minecraft.world.item.ItemStack;

/**
 * What the chests and barrels of a structure hold. A table is kept for each spec id, and a spec with more than one named
 * table in its markers can add {@code specid/tablename} for the ones that differ. Every item is one that already exists.
 *
 * <p>A chest is worth a few thousand coins on average, about what a shallow tunnel pays. The chance of a part falls
 * as its sell price rises: a part worth tens of thousands is a few in a hundred and one worth hundreds of thousands is
 * one in a hundred or less. The first drop of a table is what a chest gets when nothing else rolls, so it is a cheap one.
 *
 * <p>The last drop of a place's own table is its find, the thing that lies there and nowhere else ({@code SiteFinds}, {@code CampusFinds}). Its chance is set so
 * that about one in four of these places holds it, however many chests the place has.
 */
public final class SiteLoot {
	private static final Map<String, Loot> TABLES = new HashMap<>();

	static {
		// Wreckage of the ring that held the tunnel open: plating, tape, pipe and the odd rim of light.
		table("fallen_ring_segment",
			drop("hazard_tape", 1, 2, 0.5), drop("minecraft:iron_ingot", 2, 6, 0.7), drop("enchanted_iron", 1, 3, 0.5),
			drop("coolant_line", 1, 1, 0.25), drop("ring_plating", 1, 1, 0.12), drop("aperture_leaf", 1, 1, 0.05), drop("held_light", 1, 1, 0.01), drop("pocket_of_light", 1, 1, 0.25));
		// The crew's tidy numbered kit.
		table("closure_post",
			drop("minecraft:paper", 4, 12, 0.7), drop("hazard_tape", 1, 2, 0.5), drop("enchanted_coal", 1, 3, 0.5),
			drop("coolant_line", 1, 1, 0.2), drop("ring_plating", 1, 1, 0.08), drop("crew_tag", 1, 1, 0.01), drop("closure_notice", 1, 1, 0.07));
		// A desk of field issue and a strongbox of what the samples left.
		table("survey_station",
			drop("minecraft:paper", 4, 12, 0.7), drop("enchanted_iron", 1, 3, 0.4), drop("field_knife", 1, 1, 0.15),
			drop("survey_pole", 1, 1, 0.08), drop("pry_bar", 1, 1, 0.08), drop("plate_cutter", 1, 1, 0.02), drop("surveyors_twine", 1, 1, 0.13));
		table("survey_station/survey_strongbox",
			drop("enchanted_redstone", 1, 4, 0.6), drop("core_sample", 1, 1, 0.07), drop("rigging_cable", 1, 1, 0.07),
			drop("tide_dial", 1, 1, 0.05), drop("growth_lens", 1, 1, 0.05), drop("charged_capacitor", 1, 1, 0.01), drop("surveyors_twine", 1, 1, 0.13));
		// Held objects, and what held them.
		table("containment_annex",
			drop("enchanted_iron", 1, 4, 0.6), drop("service_tag", 1, 1, 0.2), drop("bus_cabling", 1, 1, 0.03),
			drop("spent_heat_sink", 1, 1, 0.03), drop("reworked_servo", 1, 1, 0.03), drop("charged_capacitor", 1, 1, 0.01), drop("this_way_up", 1, 1, 0.09));
		// Residue from where people were rebuilt.
		table("rebuild_floor",
			drop("minecraft:glass_bottle", 1, 3, 0.6), drop("memory_ash", 1, 2, 0.5), drop("smoke_glass", 1, 1, 0.2),
			drop("half_limb", 1, 1, 0.15), drop("rebuild_coil", 1, 1, 0.06), drop("clean_print", 1, 1, 0.03), drop("spare_hand", 1, 1, 0.09));
		// Tally sheets and small weights. The copy's own chest holds what came through with the cottage.
		table("weigh_house",
			drop("minecraft:paper", 4, 12, 0.7), drop("minecraft:bread", 1, 4, 0.5), drop("enchanted_iron", 1, 3, 0.4),
			drop("rigging_cable", 1, 1, 0.07), drop("core_sample", 1, 1, 0.05), drop("honest_scales", 1, 1, 0.13));
		table("weigh_house/copy",
			drop("enchanted_iron", 1, 4, 0.6), drop("smoke_glass", 1, 1, 0.2), drop("memory_ash", 1, 2, 0.4),
			drop("rigging_cable", 1, 1, 0.08), drop("growth_lens", 1, 1, 0.05), drop("clean_print", 1, 1, 0.03), drop("honest_scales", 1, 1, 0.13));
		// What rolls about in the jars. The best of it is in the tree that outgrew its own.
		table("sample_shelf",
			drop("minecraft:glass_bottle", 2, 6, 0.7), drop("minecraft:paper", 2, 8, 0.6), drop("enchanted_iron", 1, 3, 0.4),
			drop("specimen_jar", 1, 1, 0.2), drop("core_sample", 1, 1, 0.05), drop("air_hole_jar", 1, 1, 0.09));
		table("sample_shelf/crown",
			drop("enchanted_iron", 1, 4, 0.6), drop("specimen_jar", 1, 1, 0.3), drop("core_sample", 1, 1, 0.07),
			drop("growth_lens", 1, 1, 0.06), drop("tide_dial", 1, 1, 0.05), drop("clean_print", 1, 1, 0.03), drop("air_hole_jar", 1, 1, 0.09));
		// A later Division's issue, left at its post.
		table("last_position",
			drop("minecraft:iron_ingot", 4, 12, 0.7), drop("division_scrap", 1, 4, 0.6), drop("late_issue_plating", 1, 1, 0.06),
			drop("spent_heat_sink", 1, 1, 0.03), drop("division_helmet", 1, 1, 0.02), drop("charged_capacitor", 1, 1, 0.01), drop("range_card", 1, 1, 0.25));
		// A post that was held for years: what they lived on, what stood in the works over the door and what they were issued.
		table("held_door",
			drop("minecraft:bread", 2, 6, 0.7), drop("minecraft:glass_bottle", 2, 6, 0.6), drop("minecraft:coal", 2, 8, 0.5),
			drop("field_bread", 1, 2, 0.2));
		table("held_door/works",
			drop("minecraft:copper_ingot", 2, 8, 0.7), drop("division_scrap", 1, 4, 0.6), drop("rigging_cable", 1, 1, 0.08),
			drop("reworked_servo", 1, 1, 0.04), drop("spent_heat_sink", 1, 1, 0.03), drop("charged_capacitor", 1, 1, 0.01));
		table("held_door/post",
			drop("minecraft:iron_ingot", 4, 12, 0.7), drop("division_scrap", 1, 4, 0.6), drop("service_tag", 1, 1, 0.15),
			drop("late_issue_plating", 1, 1, 0.06), drop("muster_roll", 1, 1, 0.06), drop("division_helmet", 1, 1, 0.02), drop("doorstop", 1, 1, 0.22));
		// Places the copy got slightly wrong.
		table("inland_lighthouse",
			drop("minecraft:lantern", 1, 3, 0.7), drop("rigging_cable", 1, 1, 0.08), drop("tide_dial", 1, 1, 0.06),
			drop("fixing_lens", 1, 1, 0.03), drop("keepers_wick", 1, 1, 0.25));
		table("bridge_over_nothing",
			drop("minecraft:iron_ingot", 3, 9, 0.7), drop("minecraft:gold_ingot", 1, 3, 0.4), drop("enchanted_iron", 1, 3, 0.3),
			drop("plot_marker", 1, 1, 0.2), drop("rigging_cable", 1, 1, 0.07), drop("muster_roll", 1, 1, 0.06), drop("spare_span", 1, 1, 0.25));
		table("standing_well",
			drop("minecraft:clay_ball", 4, 16, 0.6), drop("minecraft:bucket", 1, 1, 0.5), drop("specimen_jar", 1, 1, 0.2),
			drop("tide_dial", 1, 1, 0.06), drop("growth_lens", 1, 1, 0.06), drop("well_cup", 1, 1, 0.25));
		table("doubled_barn",
			drop("minecraft:wheat", 8, 24, 0.8), drop("minecraft:hay_block", 2, 6, 0.8), drop("enchanted_wheat", 1, 4, 0.4),
			drop("growth_lens", 1, 1, 0.06), drop("tithe_ledger", 1, 1, 0.02), drop("twin_bell", 1, 1, 0.09));
		table("stair_to_nowhere",
			drop("minecraft:stone_bricks", 8, 24, 0.7), drop("plot_marker", 1, 1, 0.2), drop("cocoon_pin", 1, 1, 0.06),
			drop("fixing_lens", 1, 1, 0.02), drop("tuning_fork", 1, 1, 0.005), drop("last_step", 1, 1, 0.25));
		// The same chest three times. The last run of it is as large as a room and somebody put a real one inside.
		table("proof_row",
			drop("minecraft:paper", 4, 12, 0.7), drop("enchanted_iron", 1, 3, 0.4), drop("plot_marker", 1, 1, 0.2),
			drop("smoke_glass", 1, 1, 0.1), drop("clean_print", 1, 1, 0.02), drop("proof_stamp", 1, 1, 0.09));
		table("proof_row/blank",
			drop("minecraft:paper", 8, 24, 0.7), drop("enchanted_iron", 1, 4, 0.6), drop("memory_ash", 1, 2, 0.4),
			drop("growth_lens", 1, 1, 0.06), drop("clean_print", 1, 1, 0.05), drop("fixing_lens", 1, 1, 0.02), drop("proof_stamp", 1, 1, 0.09));
		// A wrecked lab: what was left in the stores of a place that worked on the rings. The hall of a lab city that fell into its own hole holds the same.
		for (String lab : List.of("lab_wreck_a", "lab_wreck_b", "lab_wreck_c", "lab_city_ringhall", "lab_city_crater")) {
			table(lab,
				drop("minecraft:redstone", 4, 12, 0.7), drop("hazard_tape", 1, 3, 0.5), drop("minecraft:copper_ingot", 2, 8, 0.6),
				drop("coolant_line", 1, 2, 0.3), drop("ring_cable", 1, 2, 0.25), drop("ring_plating", 1, 1, 0.15), drop("ring_segment", 1, 1, 0.08),
				drop("aperture_leaf", 1, 1, 0.06), drop("held_light", 1, 1, 0.01));
		}
		for (String hall : List.of("lab_city_ringhall", "lab_city_crater")) {
			table(hall + "/best",
				drop("ring_cable", 1, 3, 0.6), drop("coolant_line", 1, 3, 0.5), drop("ring_plating", 1, 1, 0.35), drop("ring_segment", 1, 1, 0.22),
				drop("aperture_leaf", 1, 1, 0.16), drop("ring_generator", 1, 1, 0.06), drop("held_light", 1, 1, 0.03));
		}
		// The rest of a lab city, where most of the technology was kept. The best of each building is in the spot that is hardest to get to, and
		// so is its find ({@code CampusFinds}): about three in ten of each building hold theirs.
		table("lab_city_gate",
			drop("minecraft:paper", 2, 8, 0.7), drop("hazard_tape", 1, 2, 0.5), drop("crew_tag", 1, 1, 0.01), drop("porters_keys", 1, 1, 0.05));
		table("lab_city_gate/best",
			drop("hazard_tape", 1, 3, 0.7), drop("minecraft:gold_ingot", 1, 4, 0.5), drop("porters_keys", 1, 1, 0.2), drop("lab_finder", 1, 1, 0.12), drop("crew_tag", 1, 1, 0.04));
		table("lab_city_square",
			drop("minecraft:gold_nugget", 4, 16, 0.7), drop("minecraft:paper", 2, 8, 0.5), drop("smoke_glass", 1, 1, 0.15), drop("ring_plating", 1, 1, 0.06), drop("service_tag", 1, 1, 0.1));
		table("lab_city_square/best",
			drop("minecraft:gold_ingot", 2, 6, 0.7), drop("smoke_glass", 1, 1, 0.3), drop("ring_plating", 1, 1, 0.2), drop("aperture_leaf", 1, 1, 0.12), drop("held_light", 1, 1, 0.03));
		table("lab_city_tower",
			drop("minecraft:spyglass", 1, 1, 0.3), drop("enchanted_redstone", 1, 2, 0.3), drop("lab_finder", 1, 1, 0.08));
		table("lab_city_office",
			drop("minecraft:paper", 4, 12, 0.7), drop("enchanted_redstone", 1, 2, 0.3), drop("bus_cabling", 1, 1, 0.03), drop("lab_finder", 1, 1, 0.05), drop("porters_keys", 1, 1, 0.03), drop("carbon_paper", 1, 1, 0.02));
		table("lab_city_office/best",
			drop("enchanted_redstone", 1, 4, 0.7), drop("minecraft:gold_ingot", 1, 4, 0.5), drop("porters_keys", 1, 1, 0.15), drop("lab_finder", 1, 1, 0.2), drop("bus_cabling", 1, 1, 0.08), drop("carbon_paper", 1, 1, 0.3));
		table("lab_city_dormitory",
			drop("minecraft:paper", 2, 6, 0.6), drop("minecraft:bread", 1, 4, 0.5), drop("service_tag", 1, 1, 0.15), drop("porters_keys", 1, 1, 0.06), drop("night_slippers", 1, 1, 0.02));
		table("lab_city_dormitory/best",
			drop("minecraft:gold_nugget", 4, 16, 0.7), drop("service_tag", 1, 1, 0.4), drop("memory_ash", 1, 2, 0.4), drop("porters_keys", 1, 1, 0.2), drop("crew_tag", 1, 1, 0.03), drop("night_slippers", 1, 1, 0.3));
		table("lab_city_canteen",
			drop("minecraft:bread", 2, 6, 0.7), drop("minecraft:glass_bottle", 1, 3, 0.5), drop("field_bread", 1, 2, 0.2), drop("canteen_tray", 1, 1, 0.02));
		table("lab_city_canteen/best",
			drop("minecraft:cake", 1, 1, 0.7), drop("field_bread", 1, 4, 0.6), drop("minecraft:golden_apple", 1, 2, 0.3), drop("porters_keys", 1, 1, 0.12), drop("clean_print", 1, 1, 0.03), drop("canteen_tray", 1, 1, 0.3));
		table("lab_city_workshop",
			drop("minecraft:copper_ingot", 4, 12, 0.7), drop("enchanted_iron", 1, 3, 0.4), drop("ring_cable", 1, 2, 0.25), drop("reworked_servo", 1, 1, 0.04),
			drop("spent_heat_sink", 1, 1, 0.03), drop("charged_capacitor", 1, 1, 0.01), drop("left_handed_screwdriver", 1, 1, 0.02));
		table("lab_city_workshop/best",
			drop("enchanted_iron", 2, 6, 0.7), drop("ring_cable", 1, 3, 0.5), drop("ring_segment", 1, 1, 0.14), drop("reworked_servo", 1, 1, 0.1), drop("plate_cutter", 1, 1, 0.05),
			drop("charged_capacitor", 1, 1, 0.02), drop("left_handed_screwdriver", 1, 1, 0.3));
		table("lab_city_store",
			drop("minecraft:redstone", 6, 16, 0.7), drop("coolant_line", 1, 2, 0.3), drop("ring_cable", 1, 2, 0.3), drop("ring_plating", 1, 1, 0.12),
			drop("ring_segment", 1, 1, 0.06), drop("aperture_leaf", 1, 1, 0.05), drop("long_weight", 1, 1, 0.02));
		table("lab_city_store/best",
			drop("ring_cable", 1, 3, 0.6), drop("ring_plating", 1, 1, 0.3), drop("ring_segment", 1, 1, 0.18), drop("aperture_leaf", 1, 1, 0.14), drop("held_light", 1, 1, 0.02), drop("long_weight", 1, 1, 0.3));
		table("lab_city_generator",
			drop("minecraft:coal", 4, 16, 0.7), drop("enchanted_coal", 1, 3, 0.4), drop("spent_heat_sink", 1, 1, 0.05), drop("ring_generator", 1, 1, 0.03), drop("wind_up_torch", 1, 1, 0.02));
		table("lab_city_generator/best",
			drop("enchanted_coal", 2, 6, 0.7), drop("coolant_line", 1, 3, 0.4), drop("spent_heat_sink", 1, 1, 0.12), drop("ring_generator", 1, 1, 0.1), drop("charged_capacitor", 1, 1, 0.02), drop("wind_up_torch", 1, 1, 0.3));
		table("lab_city_yard",
			drop("minecraft:iron_ingot", 2, 8, 0.6), drop("hazard_tape", 1, 3, 0.5), drop("late_issue_plating", 1, 1, 0.04), drop("cart_key", 1, 1, 0.02));
		table("lab_city_yard/best",
			drop("enchanted_iron", 2, 6, 0.7), drop("rigging_cable", 1, 1, 0.2), drop("pry_bar", 1, 1, 0.15), drop("late_issue_plating", 1, 1, 0.12), drop("ring_segment", 1, 1, 0.12), drop("cart_key", 1, 1, 0.3));
		table("lab_city_greenhouse",
			drop("minecraft:bone_meal", 4, 16, 0.7), drop("specimen_jar", 1, 1, 0.2), drop("minecraft:glowstone_dust", 2, 8, 0.4), drop("growth_lens", 1, 1, 0.05), drop("leaky_can", 1, 1, 0.02));
		table("lab_city_greenhouse/best",
			drop("specimen_jar", 1, 1, 0.6), drop("minecraft:glow_berries", 4, 16, 0.6), drop("core_sample", 1, 1, 0.15), drop("growth_lens", 1, 1, 0.16), drop("clean_print", 1, 1, 0.02), drop("leaky_can", 1, 1, 0.3));
		table("lab_city_clinic",
			drop("minecraft:glass_bottle", 1, 3, 0.6), drop("memory_ash", 1, 2, 0.4), drop("smoke_glass", 1, 1, 0.12), drop("half_limb", 1, 1, 0.1), drop("rebuild_coil", 1, 1, 0.04), drop("stethoscope", 1, 1, 0.02));
		table("lab_city_clinic/best",
			drop("memory_ash", 1, 4, 0.7), drop("half_limb", 1, 1, 0.3), drop("rebuild_coil", 1, 1, 0.15), drop("clean_print", 1, 1, 0.07), drop("stethoscope", 1, 1, 0.3));
		table("lab_city_control",
			drop("minecraft:paper", 4, 12, 0.6), drop("enchanted_redstone", 1, 3, 0.4), drop("lab_finder", 1, 1, 0.06), drop("bus_cabling", 1, 1, 0.03), drop("chart_recorder", 1, 1, 0.02));
		table("lab_city_control/best",
			drop("enchanted_redstone", 2, 6, 0.7), drop("lab_finder", 1, 1, 0.22), drop("tide_dial", 1, 1, 0.12), drop("bus_cabling", 1, 1, 0.08), drop("charged_capacitor", 1, 1, 0.02), drop("chart_recorder", 1, 1, 0.3));
		// What was left in the road and on the pavement.
		for (String thing : List.of("lab_city_van", "lab_city_bus", "lab_city_cart", "lab_city_crates")) {
			table(thing,
				drop("minecraft:paper", 1, 6, 0.6), drop("hazard_tape", 1, 2, 0.4), drop("minecraft:bread", 1, 3, 0.4), drop("coolant_line", 1, 1, 0.12), drop("service_tag", 1, 1, 0.08));
		}
	}

	private SiteLoot() {
	}

	private static Drop drop(String item, int min, int max, double chance) {
		return Loot.drop(item, min, max, chance);
	}

	private static void table(String key, Drop... drops) {
		TABLES.put(key, Loot.of(drops));
	}

	/** Adds the table of a structure written elsewhere, such as in a copy's own file. */
	public static void add(String key, Drop... drops) {
		table(key, drops);
	}

	/** The table for a marker: {@code spec/table} if there is one, else the spec's own, else nothing. */
	public static Loot table(String spec, String table) {
		Loot own = TABLES.get(spec + "/" + table);
		return own != null ? own : TABLES.getOrDefault(spec, Loot.EMPTY);
	}

	/** Every item id used by any table, so a test can check that each one exists. */
	public static List<String> itemIds() {
		List<String> ids = new ArrayList<>();
		for (Loot loot : TABLES.values()) {
			for (Drop drop : loot.drops()) {
				ids.add(drop.item());
			}
		}
		return ids;
	}

	/**
	 * Rolls the table into the empty slots of a container, one stack to a slot, and makes sure it is never left empty.
	 * Returns how many stacks went in.
	 */
	public static int fill(Container container, String spec, String table, RandomSource random) {
		Loot loot = table(spec, table);
		List<ItemStack> stacks = new ArrayList<>();
		for (Loot.Rolled rolled : loot.roll(random, 0, 1)) {
			ItemStack stack = Loot.resolve(rolled.drop().item(), rolled.count());
			if (stack != null && !stack.isEmpty()) {
				stacks.add(stack);
			}
		}
		if (stacks.isEmpty() && !loot.drops().isEmpty()) {
			Drop first = loot.drops().getFirst();
			ItemStack stack = Loot.resolve(first.item(), Math.max(1, first.min()));
			if (stack != null) {
				stacks.add(stack);
			}
		}
		int size = container.getContainerSize();
		List<Integer> free = new ArrayList<>();
		for (int slot = 0; slot < size; slot++) {
			if (container.getItem(slot).isEmpty()) {
				free.add(slot);
			}
		}
		int put = 0;
		for (ItemStack stack : stacks) {
			if (free.isEmpty()) {
				break;
			}
			container.setItem(free.remove(random.nextInt(free.size())), stack);
			put++;
		}
		return put;
	}
}
