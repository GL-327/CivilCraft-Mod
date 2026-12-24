package com.civilcraft.world.structure;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.jspecify.annotations.Nullable;

/** Which structure may appear where, and what players call it. A spec file that is not listed here is never placed. */
public final class Sites {
	/** Blocks from the Capitol where Ring I starts. */
	public static final int RING_I = 400;
	/** Blocks from the Capitol where Ring II starts. */
	public static final int RING_II = 1500;

	/**
	 * One kind of site in the server world. {@code from} is the least distance from the Capitol, or -1 when it never stands there by
	 * chance: the wrecked labs and the pieces of a lab city are put down by their own code in a place fixed in advance.
	 */
	public record Site(String id, String name, int from) {
		public boolean wild() {
			return from >= 0;
		}
	}

	private static final Map<String, Site> ALL = new LinkedHashMap<>();

	static {
		add("fallen_ring_segment", "Fallen Ring Segment", RING_I);
		add("closure_post", "Closure Post", RING_I);
		add("survey_station", "Survey Station", RING_I);
		add("containment_annex", "Containment Annex", RING_I);
		add("rebuild_floor", "Rebuild Floor", RING_I);
		add("weigh_house", "Weigh House", RING_I);
		add("sample_shelf", "Sample Shelf", RING_I);
		add("last_position", "Last Position", RING_II);
		add("inland_lighthouse", "Inland Lighthouse", RING_II);
		add("bridge_over_nothing", "Bridge Over Nothing", RING_II);
		add("standing_well", "Standing Well", RING_II);
		add("doubled_barn", "Doubled Barn", RING_II);
		add("stair_to_nowhere", "Stair to Nowhere", RING_II);
		add("proof_row", "Proof Row", RING_II);
		add("held_door", "Held Door", RING_II);
		for (String variant : List.of("a", "b", "c")) {
			add("lab_wreck_" + variant, "Wrecked Lab", -1);
		}
		for (String piece : List.of("gate", "square", "tower", "ringhall", "crater", "office", "dormitory", "canteen", "workshop", "store", "generator", "yard", "greenhouse", "clinic", "control")) {
			add("lab_city_" + piece, "Lab City", -1);
		}
	}

	private Sites() {
	}

	private static void add(String id, String name, int from) {
		ALL.put(id, new Site(id, name, from));
	}

	public static List<Site> all() {
		return List.copyOf(ALL.values());
	}

	public static @Nullable Site get(String id) {
		return ALL.get(id);
	}

	/** Whether a placed spec came from the scheduler, so it counts toward the cap and may be recycled. Unknown ids are old records and count. */
	public static boolean wild(String id) {
		Site site = ALL.get(id);
		return site == null || site.wild();
	}

	/** The folk name for players, or the id if the spec is not a known site. */
	public static String name(String id) {
		Site site = ALL.get(id);
		return site == null ? id : site.name();
	}

	/** The sites that may stand {@code distance} blocks from the Capitol. */
	public static List<Site> allowed(double distance) {
		List<Site> out = new ArrayList<>();
		for (Site site : ALL.values()) {
			if (site.wild() && distance >= site.from()) {
				out.add(site);
			}
		}
		return out;
	}
}
