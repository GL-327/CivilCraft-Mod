package com.civilcraft.politics;

import static com.civilcraft.politics.Perk.BOUNTIFUL_HARVEST;
import static com.civilcraft.politics.Perk.DEEP_VEINS;
import static com.civilcraft.politics.Perk.FISHING_RIGHTS;
import static com.civilcraft.politics.Perk.MILITIA_DRILLS;
import static com.civilcraft.politics.Perk.NIGHT_MARKET;
import static com.civilcraft.politics.Perk.OLD_GROWTH_CHARTER;
import static com.civilcraft.politics.Perk.PUBLIC_HEALERS;
import static com.civilcraft.politics.Perk.RIFT_WATCH;
import static com.civilcraft.politics.Perk.SAFE_ROADS;
import static com.civilcraft.politics.Perk.SCHOLARS_STIPEND;
import static com.civilcraft.politics.Perk.SLAYER_SUBSIDY;
import static com.civilcraft.politics.Perk.TRADE_ACCORD;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.random.RandomGenerator;
import org.jspecify.annotations.Nullable;

/**
 * The personas that stand for Chair beside the players: a few drawn from the roster at every election. Each has a
 * platform of National Perks it switches on the day it is seated and a temperament that decides how it answers a crisis.
 */
public final class Npcs {
	static final int MIN_SLATE = 3;
	static final int MAX_SLATE = 5;

	/** How a persona answers an incident. The last response of every crisis is "Do nothing". */
	public enum Temperament {
		BOLD("Bold", "Pays for the strongest answer the Treasury can afford"),
		CAREFUL("Careful", "Pays for the cheapest answer"),
		STEADY("Steady", "Takes the first answer on the list it can afford"),
		FRUGAL("Frugal", "Spends nothing and lets the incident run");

		public final String label;
		public final String about;

		Temperament(String label, String about) {
			this.label = label;
			this.about = about;
		}
	}

	public record Persona(String id, String name, String motto, Temperament temperament, List<Perk> platform) {
		UUID uuid() {
			return UUID.nameUUIDFromBytes(("civilcraft:persona:" + id).getBytes(StandardCharsets.UTF_8));
		}
	}

	static final List<Persona> ROSTER = List.of(
		new Persona("edda", "Edda Marsh", "Feed the site first.", Temperament.CAREFUL, List.of(BOUNTIFUL_HARVEST, NIGHT_MARKET)),
		new Persona("tobias", "Tobias Reed", "Dig deeper and trade freely.", Temperament.BOLD, List.of(DEEP_VEINS, TRADE_ACCORD)),
		new Persona("winifred", "Winifred Oak", "Use the woods and the water well.", Temperament.CAREFUL, List.of(OLD_GROWTH_CHARTER, FISHING_RIGHTS)),
		new Persona("harlan", "Harlan Voss", "Keep the roads open and the prices low.", Temperament.STEADY, List.of(SAFE_ROADS, TRADE_ACCORD, NIGHT_MARKET)),
		new Persona("ione", "Ione Pell", "Everyone learns, everyone mends.", Temperament.CAREFUL, List.of(SCHOLARS_STIPEND, PUBLIC_HEALERS)),
		new Persona("garrick", "Garrick Stowe", "Drill the militia and pay the hunters.", Temperament.BOLD, List.of(MILITIA_DRILLS, SLAYER_SUBSIDY, RIFT_WATCH)),
		new Persona("maud", "Maud Ellery", "Seal the tunnels and look after the hurt.", Temperament.BOLD, List.of(RIFT_WATCH, PUBLIC_HEALERS, MILITIA_DRILLS)),
		new Persona("alden", "Alden Tate", "Balance the books before anything else.", Temperament.FRUGAL, List.of(TRADE_ACCORD, NIGHT_MARKET)),
		new Persona("nell", "Nell Ashby", "Good soil and a full net.", Temperament.STEADY, List.of(FISHING_RIGHTS, BOUNTIFUL_HARVEST)),
		new Persona("silas", "Silas Brandt", "A fair bounty and a safe road home.", Temperament.BOLD, List.of(SLAYER_SUBSIDY, SAFE_ROADS)),
		new Persona("odette", "Odette Lowe", "Cheap goods, healthy people, clever children.", Temperament.CAREFUL, List.of(PUBLIC_HEALERS, SCHOLARS_STIPEND, NIGHT_MARKET)),
		new Persona("rufus", "Rufus Keane", "Spend only what the Treasury has earned.", Temperament.FRUGAL, List.of(DEEP_VEINS, OLD_GROWTH_CHARTER)));

	private static final Map<UUID, Persona> BY_ID = new HashMap<>();

	static {
		for (Persona persona : ROSTER) {
			BY_ID.put(persona.uuid(), persona);
		}
	}

	private Npcs() {
	}

	static boolean is(UUID id) {
		return BY_ID.containsKey(id);
	}

	public static @Nullable Persona of(UUID id) {
		return BY_ID.get(id);
	}

	static @Nullable Persona byKey(String key) {
		for (Persona persona : ROSTER) {
			if (persona.id().equals(key)) {
				return persona;
			}
		}
		return null;
	}

	/** Three to five distinct personas for one election. */
	static List<Persona> draw(RandomGenerator random) {
		List<Persona> pool = new ArrayList<>(ROSTER);
		Collections.shuffle(pool, random);
		return List.copyOf(pool.subList(0, MIN_SLATE + random.nextInt(MAX_SLATE - MIN_SLATE + 1)));
	}

	/** The personas standing in the current election. */
	static List<Persona> slate() {
		List<Persona> out = new ArrayList<>();
		for (String key : Government.state().slate) {
			Persona persona = byKey(key);
			if (persona != null) {
				out.add(persona);
			}
		}
		return out;
	}

	/**
	 * The index of the response a persona picks. {@code costs} lists every response in the crisis's order with
	 * "Do nothing" last. A persona never picks what the Treasury cannot pay for and falls back to doing nothing.
	 */
	public static int answer(Temperament temperament, List<Long> costs, long treasury) {
		int doNothing = costs.size() - 1;
		int pick = doNothing;
		for (int i = 0; i < doNothing; i++) {
			long cost = costs.get(i);
			if (cost > treasury) {
				continue;
			}
			switch (temperament) {
				case STEADY -> {
					return i;
				}
				case BOLD -> {
					if (pick == doNothing || cost > costs.get(pick)) {
						pick = i;
					}
				}
				case CAREFUL -> {
					if (pick == doNothing || cost < costs.get(pick)) {
						pick = i;
					}
				}
				case FRUGAL -> {
					return doNothing;
				}
			}
		}
		return pick;
	}

	/** A persona has just been seated as Chair: its platform replaces the old programme. */
	static void takeOffice(Persona persona, long now) {
		Perks.install(persona.uuid(), persona.platform(), now);
		ActLog.announce(persona.name() + " takes the Chair. Programme: " + String.join(", ", persona.platform().stream().map(perk -> perk.label).toList()) + ".");
	}
}
