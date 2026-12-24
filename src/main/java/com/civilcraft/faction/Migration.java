package com.civilcraft.faction;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Supplier;

/**
 * Turns the teams and settlements of an old save into factions, once.
 *
 * <p>Land comes first. A settlement belongs to the faction its Mayor is in, and its Mayor leads that faction. Everyone on the
 * settlement's roster is in that faction too, even when that takes them out of another team, because a place on the
 * roster is what lets someone build in the claim and a team can be rejoined. A team that loses someone to a
 * settlement carries on without them. When the Mayors of two settlements sit in one team the team keeps the settlement of
 * its own leader, or the older one, and the other Mayor starts a faction of their own with the members of their settlement
 * who were in that team. A team whose settlement has no Mayor in any team becomes a faction made of the Mayor. Nobody is
 * left without a faction who had one, nobody loses a claim and coins are not touched. Teams of more than the new limit keep
 * everyone: the limit applies to those who join later.
 */
public final class Migration {
	public record Team(String id, String name, UUID leader, List<UUID> members, long lostMember) {
	}

	public record Town(String id, String name, String color, UUID mayor, List<UUID> members, long founded) {
	}

	public record Result(List<Faction> factions, Map<String, String> holdings, List<String> notes) {
	}

	private Migration() {
	}

	public static Result run(List<Team> teams, List<Town> towns, Supplier<String> ids) {
		Map<String, Faction> factions = new LinkedHashMap<>();
		Map<UUID, Faction> byPlayer = new HashMap<>();
		Map<String, String> holdings = new LinkedHashMap<>();
		Set<String> held = new HashSet<>();
		List<String> notes = new ArrayList<>();

		for (Team team : teams) {
			if (team.members().isEmpty()) {
				continue;
			}
			Faction faction = new Faction();
			faction.id = team.id();
			faction.name = team.name() == null || team.name().isBlank() ? "Team" : team.name();
			faction.leader = team.members().contains(team.leader()) ? team.leader() : team.members().getFirst();
			faction.members = new ArrayList<>(team.members());
			faction.lostMember = team.lostMember();
			factions.put(faction.id, faction);
			faction.members.forEach(member -> byPlayer.put(member, faction));
		}

		List<Town> order = new ArrayList<>(towns);
		order.sort(Comparator.comparing((Town town) -> {
			Faction own = byPlayer.get(town.mayor());
			return own != null && town.mayor().equals(own.leader) ? 0 : 1;
		}).thenComparingLong(Town::founded).thenComparing(Town::id));

		Map<String, Faction> holder = new HashMap<>();
		for (Town town : order) {
			Faction home = byPlayer.get(town.mayor());
			if (home != null && held.contains(home.id)) {
				Faction split = fresh(town, factions, ids);
				split.members.clear();
				split.members.add(town.mayor());
				for (UUID member : town.members()) {
					if (!member.equals(town.mayor()) && byPlayer.get(member) == home) {
						split.members.add(member);
					}
				}
				for (UUID moved : split.members) {
					home.members.remove(moved);
					byPlayer.put(moved, split);
				}
				notes.add(town.name() + " has its own faction: its Mayor shared a team with the Mayor of another settlement.");
				home = split;
			} else if (home == null) {
				home = fresh(town, factions, ids);
				byPlayer.put(town.mayor(), home);
			}
			home.leader = town.mayor();
			home.color = town.color();
			held.add(home.id);
			holdings.put(town.id(), home.id);
			holder.put(town.id(), home);
		}

		for (Town town : order) {
			Faction home = holder.get(town.id());
			for (UUID member : town.members()) {
				Faction now = byPlayer.get(member);
				if (now == home) {
					continue;
				}
				if (now != null) {
					leave(now, member, factions, byPlayer, notes);
				}
				home.members.add(member);
				byPlayer.put(member, home);
			}
			if (home.members.remove(home.leader)) {
				home.members.addFirst(home.leader);
			}
		}
		for (Faction faction : factions.values()) {
			if (!faction.members.contains(faction.leader) && !faction.members.isEmpty()) {
				faction.leader = faction.members.getFirst();
			}
		}
		return new Result(new ArrayList<>(factions.values()), holdings, notes);
	}

	private static void leave(Faction from, UUID member, Map<String, Faction> factions, Map<UUID, Faction> byPlayer, List<String> notes) {
		from.members.remove(member);
		byPlayer.remove(member);
		if (from.members.isEmpty()) {
			factions.remove(from.id);
			notes.add(from.name + " had nobody left once its members joined settlements and was dropped.");
		} else if (from.leader.equals(member)) {
			from.leader = from.members.getFirst();
		}
	}

	private static Faction fresh(Town town, Map<String, Faction> factions, Supplier<String> ids) {
		Faction faction = new Faction();
		faction.id = ids.get();
		faction.name = uniqueName(town.name(), factions.values());
		faction.leader = town.mayor();
		faction.members.add(town.mayor());
		faction.color = town.color();
		factions.put(faction.id, faction);
		return faction;
	}

	/** A name a faction may have, from a settlement's: letters, digits, spaces and underscores, 3 to 16 long, and not taken. */
	static String uniqueName(String wanted, Iterable<Faction> taken) {
		String base = wanted == null ? "" : wanted.replaceAll("[^A-Za-z0-9_ ]", "").trim().replaceAll("\\s+", " ");
		if (base.length() < FactionNames.MIN) {
			base = "Outstation";
		}
		base = base.substring(0, Math.min(FactionNames.MAX, base.length())).trim();
		String name = base;
		for (int n = 2; used(name, taken); n++) {
			String tail = " " + n;
			name = base.substring(0, Math.min(base.length(), FactionNames.MAX - tail.length())).trim() + tail;
		}
		return name;
	}

	private static boolean used(String name, Iterable<Faction> taken) {
		for (Faction faction : taken) {
			if (name.equalsIgnoreCase(faction.name)) {
				return true;
			}
		}
		return false;
	}
}
