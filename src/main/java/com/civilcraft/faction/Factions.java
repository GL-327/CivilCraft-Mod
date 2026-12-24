package com.civilcraft.faction;

import com.civilcraft.core.config.Config;
import com.civilcraft.CivilCraft;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.MainMenu;
import com.civilcraft.core.hud.Sidebar;
import com.civilcraft.core.player.Pool;
import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.DyeRgb;
import com.civilcraft.core.text.Txt;
import com.civilcraft.level.PlayerLevels;
import com.civilcraft.research.Research;
import com.civilcraft.settlement.Role;
import com.civilcraft.settlement.Settlement;
import com.civilcraft.settlement.Settlements;
import com.civilcraft.settlement.Tags;
import com.civilcraft.stats.PlayerStats;
import com.civilcraft.stats.Stat;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.world.boss.EventSites;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.Items;
import org.jspecify.annotations.Nullable;

/**
 * Every faction: a few files the chip keeps together. A faction is free to start and holds {@link FactionRules#BASE_MEMBERS}
 * to begin with. Its members cannot hurt one another, they share their progress (see {@link Pool}) and one research tree, and
 * their positions show on the sidebar and the minimap. Somebody gets in when three quarters of the members say so.
 *
 * <p>A faction's settlement is the faction's own. The faction's roster is the settlement's: whatever changes one
 * changes the other, and the settlement keeps only the ranks. Each time the average file level of all members passes a
 * multiple of {@link FactionRules#MARK} the faction picks a perk ({@link FactionPerk}).
 *
 * <p>Each gain is still saved against the player who earned it, so leaving splits the rest back: everyone keeps only
 * what they earned themselves, and both sides are told what went. Research is the exception. Joining gives a player
 * everything the faction has researched and the faction everything they have, and leaving takes none of it away. So that this
 * cannot be used to hand a whole tree round the server, someone who left a faction waits {@link FactionRules#REJOIN_DAYS} days
 * before joining another and a faction that lost a member waits as long before it takes a new one.
 */
public final class Factions {
	private static final long BALLOT_MILLIS = 3 * 86_400_000L;
	private static final int SIDEBAR_MATES = 3;
	private static final int SIDEBAR_NAME = 10;
	private static final String[] FIRST_COLOURS = {"red", "orange", "yellow", "lime", "cyan", "light_blue", "purple", "magenta", "pink"};

	static final class Data {
		Map<String, Faction> factions = new LinkedHashMap<>();
		/** When each player last left a faction, in milliseconds, by their id. */
		Map<String, Long> left = new HashMap<>();
		List<Ballot> ballots = new ArrayList<>();
		boolean migrated;
	}

	/** The file teams were saved in before they became factions. */
	static final class LegacyTeams {
		Map<String, LegacyTeam> teams = new LinkedHashMap<>();
		Map<String, Long> left = new HashMap<>();
	}

	static final class LegacyTeam {
		String id = "";
		String name = "";
		UUID leader;
		List<UUID> members = new ArrayList<>();
		long lostMember;
	}

	public static class Prefs {
		/** Whether this player's position goes to their faction and the faction's comes to them. */
		public boolean coords = true;
	}

	private static final ProfileKey<Prefs> PREFS = ProfileKey.of("team", Prefs.class, Prefs::new);
	private static final JsonStore<Data> STORE = JsonStore.open("factions.json", Data.class, Data::new);
	private static final JsonStore<LegacyTeams> LEGACY = JsonStore.open("teams.json", LegacyTeams.class, LegacyTeams::new);

	private Factions() {
	}

	public static void init() {
		Damage.restrictPvp((attacker, victim) -> !together(attacker.getUUID(), victim.getUUID()));
		Pool.setMembers(Factions::members);
		Research.setTeam(Factions::members, player -> FactionRules.costFactor(size(player)));
		PlayerStats.addSource((player, out) -> {
			Faction faction = of(player.getUUID());
			if (faction != null) {
				out.add(Stat.HEALTH, faction.count(FactionPerk.HEALTH) * FactionPerk.HEALTH_EACH);
				out.add(Stat.HEALTH_REGEN, faction.count(FactionPerk.STAMINA) * FactionPerk.REGEN_EACH);
				out.add(Stat.DEFENSE, faction.count(FactionPerk.DEFENSE) * FactionPerk.DEFENSE_EACH);
				out.add(Stat.SKILL_WISDOM, faction.count(FactionPerk.WISDOM) * FactionPerk.WISDOM_EACH);
			}
		});
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			migrate();
			Tags.refreshAll();
			Tasks.every(20 * 60 * 5, Factions::refreshAllMarks);
		});
		MainMenu.add(43, Icon.of(Items.SHIELD).name("&bFaction &7(/f)").lore("&7Play together: no friendly fire,", "&7shared progress, a settlement and perks"), FactionMenu::open);
		MainMenu.addSummary(Factions::sidebar);
		Sidebar.addHeading(32, player -> {
			Faction faction = of(player.getUUID());
			return faction == null ? null : Txt.of("&d&l" + label(faction) + " &f" + online(faction) + "&7/&f" + faction.members.size());
		});
		for (int i = 0; i < SIDEBAR_MATES; i++) {
			int index = i;
			Sidebar.addDetail(33 + i, player -> whereLine(player, index));
		}
		FactionCommand.init();
	}

	// who is where

	/** True and a word to the player while factions are switched off. */
	static boolean shut(ServerPlayer player) {
		if (Config.get().factions) {
			return false;
		}
		Txt.send(player, "&7Factions are closed for repairs. Yours is kept as it is.");
		return true;
	}

	public static List<Faction> all() {
		return List.copyOf(STORE.get().factions.values());
	}

	public static @Nullable Faction byId(@Nullable String id) {
		return id == null ? null : STORE.get().factions.get(id);
	}

	public static @Nullable Faction of(UUID player) {
		for (Faction faction : STORE.get().factions.values()) {
			if (faction.members.contains(player)) {
				return faction;
			}
		}
		return null;
	}

	public static @Nullable Faction named(String name) {
		for (Faction faction : STORE.get().factions.values()) {
			if (name.trim().equalsIgnoreCase(faction.name)) {
				return faction;
			}
		}
		return null;
	}

	public static boolean together(UUID a, UUID b) {
		Faction faction = of(a);
		return faction != null && !a.equals(b) && faction.members.contains(b);
	}

	/** Everyone in the player's faction, the player included. Just the player when they have none. */
	public static List<UUID> members(UUID player) {
		Faction faction = of(player);
		return faction == null ? List.of(player) : List.copyOf(faction.members);
	}

	public static int size(UUID player) {
		Faction faction = of(player);
		return faction == null ? 1 : faction.members.size();
	}

	/** Whether {@code user} may open, collect from and fuel what {@code owner} owns. */
	public static boolean mayShare(UUID user, UUID owner) {
		return FactionRules.mayShare(user, owner, Factions::of);
	}

	public static int capacity(Faction faction) {
		return FactionRules.capacity(faction.count(FactionPerk.SLOT));
	}

	/** How many more minions each member of the player's faction may place. */
	public static int minionBonus(UUID player) {
		Faction faction = of(player);
		return faction == null ? 0 : faction.count(FactionPerk.MINIONS);
	}

	/** What to call a faction. One from before names is just "Faction". */
	public static String label(Faction faction) {
		return faction.name == null || faction.name.isBlank() ? "Faction" : faction.name;
	}

	public static @Nullable Settlement settlement(Faction faction) {
		return Settlements.ofFaction(faction.id);
	}

	/** The colour code of a faction for {@link Txt}. */
	public static String code(Faction faction) {
		return String.format("&#%06x", rgb(faction.color));
	}

	public static int rgb(String dye) {
		return DyeRgb.text(DyeColor.byName(dye, DyeColor.WHITE)) & 0xFFFFFF;
	}

	/** The colour a player's name takes, or -1 when they have no faction. */
	public static int nameColour(UUID player) {
		Faction faction = of(player);
		return faction == null ? -1 : rgb(faction.color);
	}

	/** Saves what a menu changed on a faction. */
	static void save() {
		STORE.markDirty();
	}

	public static String nameOf(UUID player) {
		return Settlements.nameOf(player);
	}

	/** The letters that stand for a faction in front of members' names. */
	public static String tag(Faction faction) {
		String letters = label(faction).replaceAll("[^A-Za-z0-9]", "").toUpperCase();
		return letters.substring(0, Math.min(4, letters.length()));
	}

	public static void recolour(Faction faction, String dye) {
		faction.color = dye;
		Settlement settlement = settlement(faction);
		if (settlement != null) {
			settlement.color = dye;
			Settlements.changed();
		}
		STORE.markDirty();
		Tags.refreshAll();
	}

	// starting one

	/** A faction under the player's own name, for one started by inviting someone. The leader can rename it. */
	public static @Nullable Faction create(ServerPlayer player) {
		return create(player, null);
	}

	/** Starts a faction called {@code typed}, or after the player when nothing was typed. */
	public static @Nullable Faction create(ServerPlayer player, @Nullable String typed) {
		if (shut(player)) {
			return null;
		}
		if (of(player.getUUID()) != null) {
			Txt.send(player, "&cYou are in a faction already. &f/f leave &cfirst.");
			return null;
		}
		String wait = waitText(player.getUUID());
		if (wait != null) {
			Txt.send(player, "&cYou were in a faction that broke up or that you left not long ago. You can be in one again in " + wait + ".");
			return null;
		}
		Faction faction = new Faction();
		faction.id = UUID.randomUUID().toString().substring(0, 8);
		if (typed == null) {
			faction.name = named(player.getPlainTextName()) == null ? player.getPlainTextName() : "Faction " + faction.id.substring(0, 4);
		} else {
			faction.name = FactionNames.tidy(typed);
			String problem = nameProblem(faction.name, null);
			if (problem != null) {
				Txt.send(player, "&c" + problem);
				return null;
			}
		}
		faction.color = FIRST_COLOURS[Math.floorMod(faction.id.hashCode(), FIRST_COLOURS.length)];
		faction.leader = player.getUUID();
		faction.members.add(player.getUUID());
		STORE.get().factions.put(faction.id, faction);
		STORE.markDirty();
		Tags.refreshAll();
		Txt.send(player, "&aFaction &b" + faction.name + " &astarted. It holds " + FactionRules.BASE_MEMBERS + " to begin with. Ask someone with &f/f invite <player>&7."
			+ (typed == null ? " Name it with &f/f rename <name>&7." : ""));
		return faction;
	}

	public static boolean rename(ServerPlayer player, String typed) {
		if (shut(player)) {
			return false;
		}
		Faction faction = of(player.getUUID());
		if (faction == null || !faction.leader.equals(player.getUUID())) {
			Txt.send(player, "&cOnly the one who leads a faction can name it.");
			return false;
		}
		String name = FactionNames.tidy(typed);
		String problem = nameProblem(name, faction);
		if (problem != null) {
			Txt.send(player, "&c" + problem);
			return false;
		}
		faction.name = name;
		STORE.markDirty();
		Tags.refreshAll();
		tell(faction, "&7The faction is called &b" + name + " &7now.");
		return true;
	}

	private static @Nullable String nameProblem(String name, @Nullable Faction renaming) {
		String problem = FactionNames.problem(name);
		Faction other = problem == null ? named(name) : null;
		return other != null && other != renaming ? "There is a faction called " + other.name + " already." : problem;
	}

	// getting in

	/** Why this faction cannot take someone new now, or null. */
	static @Nullable String closed(Faction faction) {
		if (faction.members.size() >= capacity(faction)) {
			return label(faction) + " holds " + capacity(faction) + " at most and is full.";
		}
		String wait = waitText(faction.lostMember);
		return wait == null ? null : label(faction) + " lost a member not long ago. It can take someone new in " + wait + ".";
	}

	static @Nullable Ballot ballot(Faction faction, UUID applicant) {
		long now = System.currentTimeMillis();
		STORE.get().ballots.removeIf(ballot -> ballot.until < now);
		for (Ballot ballot : STORE.get().ballots) {
			if (ballot.faction.equals(faction.id) && ballot.applicant.equals(applicant)) {
				return ballot;
			}
		}
		return null;
	}

	/** The open ballots of a faction. */
	public static List<Ballot> ballots(Faction faction) {
		long now = System.currentTimeMillis();
		STORE.get().ballots.removeIf(ballot -> ballot.until < now);
		return STORE.get().ballots.stream().filter(ballot -> ballot.faction.equals(faction.id)).toList();
	}

	/** Invitations waiting for this player to say yes. */
	public static List<Faction> invitations(UUID player) {
		long now = System.currentTimeMillis();
		List<Faction> found = new ArrayList<>();
		for (Ballot ballot : STORE.get().ballots) {
			Faction faction = byId(ballot.faction);
			if (faction != null && ballot.applicant.equals(player) && !ballot.agreed && ballot.until >= now) {
				found.add(faction);
			}
		}
		return found;
	}

	private static Ballot open(Faction faction, UUID applicant) {
		Ballot ballot = ballot(faction, applicant);
		if (ballot == null) {
			ballot = new Ballot();
			ballot.faction = faction.id;
			ballot.applicant = applicant;
			ballot.until = System.currentTimeMillis() + BALLOT_MILLIS;
			STORE.get().ballots.add(ballot);
		}
		return ballot;
	}

	/** The player asks to join. The members vote. */
	public static boolean request(ServerPlayer player, Faction faction) {
		if (shut(player)) {
			return false;
		}
		if (of(player.getUUID()) != null) {
			Txt.send(player, "&cYou are in a faction already.");
			return false;
		}
		String wait = waitText(player.getUUID());
		if (wait != null) {
			Txt.send(player, "&cYou left a faction not long ago. You can join one again in " + wait + ".");
			return false;
		}
		String closed = closed(faction);
		if (closed != null) {
			Txt.send(player, "&c" + closed);
			return false;
		}
		Ballot ballot = open(faction, player.getUUID());
		ballot.agreed = true;
		STORE.markDirty();
		Txt.send(player, "&7Asked &b" + label(faction) + " &7to take you. " + FactionRules.needed(faction.members.size()) + " of its " + faction.members.size()
			+ " must say yes. It stays open for three days.");
		tell(faction, "&b" + player.getPlainTextName() + " &7asks to join. &f/f yes " + player.getPlainTextName() + " &7or &f/f no " + player.getPlainTextName() + "&7, or open &f/f&7. "
			+ FactionRules.needed(faction.members.size()) + " yes are needed.");
		settle(faction, ballot);
		return true;
	}

	/** The leader asks someone to join. The invitation counts as the leader's yes. */
	public static boolean invite(ServerPlayer leader, ServerPlayer target) {
		if (shut(leader)) {
			return false;
		}
		Faction faction = of(leader.getUUID());
		if (faction == null) {
			faction = create(leader);
			if (faction == null) {
				return false;
			}
		}
		if (!faction.leader.equals(leader.getUUID())) {
			Txt.send(leader, "&cOnly the one who leads the faction can invite. Anyone can vote on a request.");
			return false;
		}
		if (target == leader || of(target.getUUID()) != null) {
			Txt.send(leader, "&c" + target.getPlainTextName() + " is in a faction already.");
			return false;
		}
		String closed = closed(faction);
		if (closed != null) {
			Txt.send(leader, "&c" + closed);
			return false;
		}
		String wait = waitText(target.getUUID());
		if (wait != null) {
			Txt.send(leader, "&c" + target.getPlainTextName() + " left a faction not long ago and can join one in " + wait + ".");
			return false;
		}
		Ballot ballot = open(faction, target.getUUID());
		ballot.vote(leader.getUUID(), true);
		STORE.markDirty();
		Txt.send(leader, "&7Asked &f" + target.getPlainTextName() + " &7to join. Your invitation is your yes; " + FactionRules.needed(faction.members.size()) + " of "
			+ faction.members.size() + " are needed.");
		String joinCommand = "/f accept " + label(faction);
		Component accept = Txt.of("&b" + leader.getPlainTextName() + " &7asks you to join &b" + label(faction) + "&7: no friendly fire, a share of each other's XP and one research tree. &a[Click to accept]")
			.copy().withStyle(style -> style.withClickEvent(new net.minecraft.network.chat.ClickEvent.RunCommand(joinCommand)));
		target.sendSystemMessage(accept);
		settle(faction, ballot);
		return true;
	}

	/** An invited player says yes. */
	public static boolean accept(ServerPlayer player, @Nullable Faction which) {
		if (shut(player)) {
			return false;
		}
		Faction faction = which;
		if (faction == null) {
			List<Faction> invitations = invitations(player.getUUID());
			faction = invitations.size() == 1 ? invitations.getFirst() : null;
			if (faction == null) {
				Txt.send(player, invitations.isEmpty() ? "&cNobody has asked you to join a faction lately." : "&cMore than one has asked you. Say which: &f/f accept <name>");
				return false;
			}
		}
		Ballot ballot = ballot(faction, player.getUUID());
		if (ballot == null || ballot.agreed) {
			Txt.send(player, "&c" + label(faction) + " has not asked you to join.");
			return false;
		}
		if (of(player.getUUID()) != null) {
			Txt.send(player, "&cYou are in a faction already.");
			return false;
		}
		ballot.agreed = true;
		STORE.markDirty();
		settle(faction, ballot);
		if (of(player.getUUID()) == null) {
			Txt.send(player, "&7You said yes. " + label(faction) + " needs " + FactionRules.needed(faction.members.size()) + " of its " + faction.members.size() + " to agree.");
		}
		return true;
	}

	/** A member votes on somebody who wants in. */
	public static boolean vote(ServerPlayer member, UUID applicant, boolean yes) {
		if (shut(member)) {
			return false;
		}
		Faction faction = of(member.getUUID());
		Ballot ballot = faction == null ? null : ballot(faction, applicant);
		if (ballot == null) {
			Txt.send(member, "&cNobody by that name is waiting on your faction.");
			return false;
		}
		ballot.vote(member.getUUID(), yes);
		STORE.markDirty();
		tell(faction, "&b" + member.getPlainTextName() + " &7voted " + (yes ? "&ayes" : "&cno") + " &7on &f" + Settlements.nameOf(applicant) + "&7. "
			+ ballot.yes.stream().filter(faction.members::contains).count() + " of " + FactionRules.needed(faction.members.size()) + " yes.");
		settle(faction, ballot);
		return true;
	}

	/** Lets in or turns down whoever the votes have decided for. */
	static void settle(Faction faction, Ballot ballot) {
		Ballot.Outcome outcome = ballot.outcome(faction.members);
		if (outcome == Ballot.Outcome.OPEN) {
			return;
		}
		STORE.get().ballots.remove(ballot);
		STORE.markDirty();
		ServerPlayer applicant = Tasks.server().getPlayerList().getPlayer(ballot.applicant);
		if (outcome == Ballot.Outcome.REFUSED) {
			if (applicant != null) {
				Txt.send(applicant, "&c" + label(faction) + " said no.");
			}
			tell(faction, "&7" + Settlements.nameOf(ballot.applicant) + " was turned down.");
			return;
		}
		if (of(ballot.applicant) != null || closed(faction) != null) {
			if (applicant != null) {
				Txt.send(applicant, "&c" + label(faction) + " agreed but cannot take you now.");
			}
			return;
		}
		admit(faction, ballot.applicant);
	}

	private static void resettle(Faction faction) {
		for (Ballot ballot : new ArrayList<>(ballots(faction))) {
			settle(faction, ballot);
		}
	}

	/** Puts a player in. Their other open asks are dropped. */
	static void admit(Faction faction, UUID player) {
		faction.members.add(player);
		STORE.get().ballots.removeIf(ballot -> ballot.applicant.equals(player));
		STORE.markDirty();
		Pool.changed(faction.members);
		// One tree from here on: everyone has what anyone had.
		Research.link(faction.members);
		rosterChanged(faction);
		refreshMarks(faction);
		tell(faction, "&b" + Settlements.nameOf(player) + " &7joined the faction. Your progress is added up now and research is one tree. Pushing it on costs &f"
			+ Math.round((FactionRules.costFactor(faction.members.size()) - 1) * 100) + "% &7more.");
	}

	// going

	public static boolean leave(ServerPlayer player) {
		if (shut(player)) {
			return false;
		}
		Faction faction = of(player.getUUID());
		if (faction == null) {
			Txt.send(player, "&cYou are not in a faction.");
			return false;
		}
		if (faction.leader.equals(player.getUUID()) && faction.members.size() == 1 && settlement(faction) != null) {
			Txt.send(player, "&cYour faction holds a settlement. Hand the faction on or disband the settlement with &f/town disband &cfirst.");
			return false;
		}
		removeMember(faction, player.getUUID(), "&7You left the faction.", "&b" + player.getPlainTextName() + " &7left the faction");
		return true;
	}

	static boolean kick(ServerPlayer player, UUID target) {
		if (shut(player)) {
			return false;
		}
		Faction faction = of(player.getUUID());
		if (faction == null || !faction.leader.equals(player.getUUID()) || target.equals(player.getUUID()) || !faction.has(target)) {
			Txt.send(player, "&cYou can only remove someone from a faction you lead.");
			return false;
		}
		removeMember(faction, target, "&7You were removed from the faction.", "&b" + Settlements.nameOf(target) + " &7was removed from the faction");
		return true;
	}

	/** Hands the lead to another member. The Mayor of the settlement changes with it. */
	public static boolean setLeader(Faction faction, UUID target) {
		if (!faction.has(target) || faction.leader.equals(target)) {
			return false;
		}
		faction.leader = target;
		STORE.markDirty();
		rosterChanged(faction);
		tell(faction, "&b" + Settlements.nameOf(target) + " &7leads the faction now.");
		return true;
	}

	/**
	 * Takes a member out and tells both sides what went with the other: each keeps only what they earned, research aside.
	 * When the faction is left with nobody it ends.
	 */
	public static void removeMember(Faction faction, UUID member, String told, String toldFaction) {
		List<UUID> rest = new ArrayList<>(faction.members);
		rest.remove(member);
		Map<String, Long> leaverBefore = Pool.snapshot(member);
		Map<String, Long> restBefore = rest.isEmpty() ? Map.of() : Pool.snapshot(rest.getFirst());
		take(faction, member);
		List<UUID> touched = new ArrayList<>(rest);
		touched.add(member);
		Pool.changed(touched);
		String kept = Pool.changes(leaverBefore, Pool.snapshot(member));
		ServerPlayer leaver = Tasks.server().getPlayerList().getPlayer(member);
		if (leaver != null) {
			Txt.send(leaver, told + " What you researched together stays yours. The rest goes back to what you earned yourself"
				+ (kept.isEmpty() ? "." : ": &f" + kept + "&7."));
		}
		if (rest.isEmpty()) {
			return;
		}
		String went = Pool.changes(restBefore, Pool.snapshot(rest.getFirst()));
		String text = toldFaction + (went.isEmpty() ? "." : ". What they earned went with them: &f" + went + "&7.");
		rest.forEach(id -> {
			ServerPlayer online = Tasks.server().getPlayerList().getPlayer(id);
			if (online != null) {
				Txt.send(online, text);
			}
		});
	}

	/** Takes a member out. The longest standing member leads if the leader went. */
	private static void take(Faction faction, UUID member) {
		boolean shared = faction.members.size() > 1;
		faction.members.remove(member);
		if (shared) {
			// A faction of one shared nothing, so leaving it costs no wait.
			STORE.get().left.put(member.toString(), System.currentTimeMillis());
			faction.lostMember = System.currentTimeMillis();
		}
		if (faction.members.isEmpty()) {
			STORE.get().factions.remove(faction.id);
			STORE.get().ballots.removeIf(ballot -> ballot.faction.equals(faction.id));
		} else if (faction.leader.equals(member)) {
			Settlement settlement = settlement(faction);
			UUID heir = faction.members.getFirst();
			if (settlement != null) {
				for (UUID steward : settlement.holding(Role.STEWARD)) {
					if (faction.members.contains(steward)) {
						heir = steward;
						break;
					}
				}
			}
			faction.leader = heir;
		}
		STORE.markDirty();
		if (STORE.get().factions.containsKey(faction.id)) {
			rosterChanged(faction);
			resettle(faction);
		}
		Tags.refreshAll();
	}

	/** Makes the settlement's roster the faction's. Ranks stay as they were; the leader is the Mayor. */
	public static void rosterChanged(Faction faction) {
		Settlement settlement = settlement(faction);
		if (settlement == null) {
			return;
		}
		settlement.members.keySet().removeIf(id -> !faction.members.contains(id));
		long now = System.currentTimeMillis();
		for (UUID id : faction.members) {
			if (!settlement.members.containsKey(id)) {
				Settlement.Member member = new Settlement.Member();
				member.joined = now;
				settlement.members.put(id, member);
			}
		}
		settlement.members.forEach((id, member) -> {
			if (id.equals(faction.leader)) {
				member.role = Role.MAYOR;
			} else if (member.role == Role.MAYOR) {
				member.role = Role.STEWARD;
			}
		});
		Settlements.changed();
		Tags.refreshAll();
	}

	/** A settlement founded by this faction's leader is the faction's. */
	public static void hold(Faction faction, Settlement settlement) {
		settlement.factionId = faction.id;
		settlement.color = faction.color;
		rosterChanged(faction);
	}

	/** The faction a founder's settlement will belong to: their own, or one started for the occasion under the settlement's name. */
	public static @Nullable Faction forFounding(ServerPlayer player, String settlementName) {
		Faction faction = of(player.getUUID());
		if (faction != null) {
			return faction;
		}
		Faction fresh = new Faction();
		fresh.id = UUID.randomUUID().toString().substring(0, 8);
		fresh.name = Migration.uniqueName(settlementName, STORE.get().factions.values());
		fresh.color = FIRST_COLOURS[Math.floorMod(fresh.id.hashCode(), FIRST_COLOURS.length)];
		fresh.leader = player.getUUID();
		fresh.members.add(player.getUUID());
		STORE.get().factions.put(fresh.id, fresh);
		STORE.markDirty();
		return fresh;
	}

	// perks

	public static double average(Faction faction) {
		return FactionRules.average(faction.members, Factions::levelOf);
	}

	private static int levelOf(UUID id) {
		ServerPlayer online = Tasks.server().getPlayerList().getPlayer(id);
		return online != null ? PlayerLevels.level(online) : PlayerLevels.savedLevel(Profiles.of(id));
	}

	public static int pending(Faction faction) {
		return FactionRules.pending(faction.marks, faction.picks.size());
	}

	/** Moves the faction's marks up to the average now and says so when a new pick has been earned. */
	public static void refreshMarks(Faction faction) {
		int before = faction.marks;
		faction.marks = FactionRules.advance(faction.marks, average(faction));
		if (faction.marks > before) {
			STORE.markDirty();
			tell(faction, "&dThe average file level reached " + faction.marks * FactionRules.MARK + ". The faction can pick a perk. Open &f/f&d.");
		}
	}

	private static void refreshAllMarks() {
		for (Faction faction : all()) {
			refreshMarks(faction);
		}
	}

	public static boolean pick(ServerPlayer player, FactionPerk perk) {
		if (shut(player)) {
			return false;
		}
		Faction faction = of(player.getUUID());
		if (faction == null || !faction.leader.equals(player.getUUID())) {
			Txt.send(player, "&cOnly the one who leads a faction picks its perks.");
			return false;
		}
		refreshMarks(faction);
		if (pending(faction) <= 0) {
			Txt.send(player, "&cNo pick is waiting. The next comes at an average file level of " + (faction.marks + 1) * FactionRules.MARK + ".");
			return false;
		}
		faction.picks.add(perk.name());
		STORE.markDirty();
		tell(faction, "&dThe faction took &f" + perk.label + "&d: " + perk.text + ".");
		faction.members.forEach(id -> {
			ServerPlayer online = Tasks.server().getPlayerList().getPlayer(id);
			if (online != null) {
				PlayerStats.invalidate(online);
			}
		});
		return true;
	}

	// positions

	/** Whether this player and their faction see where each other are. On unless the player turned it off. */
	public static boolean sharesCoords(ServerPlayer player) {
		return Profiles.of(player).get(PREFS).coords;
	}

	public static boolean toggleCoords(ServerPlayer player) {
		Prefs prefs = Profiles.of(player).get(PREFS);
		prefs.coords = !prefs.coords;
		Profiles.of(player).markDirty();
		Txt.send(player, prefs.coords ? "&7Your faction sees where you are and you see where they are."
			: "&7Your faction no longer sees where you are and you no longer see where they are.");
		Sidebar.touch(player);
		return prefs.coords;
	}

	/** The members this player is shown the position of: those online who share theirs, while the player shares too. */
	public static List<ServerPlayer> located(ServerPlayer player) {
		Faction faction = of(player.getUUID());
		if (faction == null || !sharesCoords(player)) {
			return List.of();
		}
		List<ServerPlayer> out = new ArrayList<>();
		for (UUID id : faction.members) {
			ServerPlayer mate = id.equals(player.getUUID()) ? null : Tasks.server().getPlayerList().getPlayer(id);
			if (mate != null && sharesCoords(mate)) {
				out.add(mate);
			}
		}
		return out;
	}

	/** How far and which way a mate is from the viewer, or the name of their world when it is not the viewer's. */
	static String bearing(ServerPlayer viewer, ServerPlayer mate) {
		if (mate.level() != viewer.level()) {
			return "&8" + mate.level().dimension().identifier().getPath().replace('_', ' ');
		}
		double dx = mate.getX() - viewer.getX();
		double dz = mate.getZ() - viewer.getZ();
		double distance = Math.hypot(dx, dz);
		return distance < 8 ? "&anear you" : "&f" + Txt.compact(Math.round(distance)) + "m &7" + EventSites.compass(dx, dz);
	}

	/** Where a mate stands, as "120 64 -300", with the name of their world after it when it is not the viewer's. */
	static String where(ServerPlayer viewer, ServerPlayer mate) {
		BlockPos at = mate.blockPosition();
		String place = at.getX() + " " + at.getY() + " " + at.getZ();
		return mate.level() == viewer.level() ? place : place + " &8" + mate.level().dimension().identifier().getPath().replace('_', ' ');
	}

	private static @Nullable Component whereLine(ServerPlayer player, int index) {
		List<ServerPlayer> mates = located(player);
		if (index >= mates.size()) {
			return null;
		}
		ServerPlayer mate = mates.get(index);
		String name = mate.getPlainTextName();
		return Txt.of("&d" + (name.length() > SIDEBAR_NAME ? name.substring(0, SIDEBAR_NAME - 1) + "." : name) + " " + bearing(player, mate));
	}

	// small things

	/** How long until this player may be in a faction again, as "2 days" or "5 hours", or null when they may now. */
	static @Nullable String waitText(UUID player) {
		Long left = STORE.get().left.get(player.toString());
		return left == null ? null : waitText(left);
	}

	static @Nullable String waitText(long left) {
		long remaining = left <= 0 ? 0 : left + FactionRules.REJOIN_DAYS * 86_400_000L - System.currentTimeMillis();
		if (remaining <= 0) {
			return null;
		}
		long hours = Math.max(1, remaining / 3_600_000L);
		return hours >= 48 ? hours / 24 + " days" : hours + " hours";
	}

	public static void tell(Faction faction, String text) {
		for (UUID id : faction.members) {
			ServerPlayer online = Tasks.server().getPlayerList().getPlayer(id);
			if (online != null) {
				Txt.send(online, text);
			}
		}
	}

	/** One line for the sidebar: how many of the faction are online, or null without one. */
	public static @Nullable String sidebar(ServerPlayer player) {
		Faction faction = of(player.getUUID());
		return faction == null ? null : "&b" + label(faction) + " &f" + online(faction) + "&7/&f" + faction.members.size() + " &7online";
	}

	static int online(Faction faction) {
		int online = 0;
		for (UUID id : faction.members) {
			online += Tasks.server().getPlayerList().getPlayer(id) != null ? 1 : 0;
		}
		return online;
	}

	// the move from teams

	/** Once per save: every team becomes a faction and every settlement the holding of its Mayor's faction. Both files are copied first. */
	private static void migrate() {
		Data data = STORE.get();
		if (data.migrated) {
			return;
		}
		backup("teams.json", LEGACY);
		backup("settlements.json", null);
		List<Migration.Team> teams = new ArrayList<>();
		for (LegacyTeam team : LEGACY.get().teams.values()) {
			if (team.leader != null) {
				teams.add(new Migration.Team(team.id, team.name, team.leader, team.members, team.lostMember));
			}
		}
		List<Migration.Town> towns = new ArrayList<>();
		for (Settlement settlement : Settlements.all()) {
			if (settlement.factionId == null || byId(settlement.factionId) == null) {
				towns.add(new Migration.Town(settlement.id, settlement.name, settlement.color, settlement.mayor(),
					new ArrayList<>(settlement.members.keySet()), settlement.foundedAt));
			}
		}
		Migration.Result result = Migration.run(teams, towns, () -> UUID.randomUUID().toString().substring(0, 8));
		for (Faction faction : result.factions()) {
			data.factions.put(faction.id, faction);
		}
		data.left.putAll(LEGACY.get().left);
		result.holdings().forEach((town, factionId) -> {
			Settlement settlement = Settlements.byId(town);
			Faction faction = byId(factionId);
			if (settlement != null && faction != null) {
				settlement.factionId = factionId;
				settlement.color = faction.color;
				rosterChanged(faction);
			}
		});
		for (Faction faction : data.factions.values()) {
			faction.marks = FactionRules.advance(0, average(faction));
		}
		data.migrated = true;
		STORE.markDirty();
		Settlements.changed();
		result.notes().forEach(note -> CivilCraft.LOGGER.info("Factions: {}", note));
		CivilCraft.LOGGER.info("Factions: {} teams and {} settlements became {} factions.", teams.size(), towns.size(), data.factions.size());
	}

	private static void backup(String file, @Nullable JsonStore<?> store) {
		Path path = store != null ? store.file() : Settlements.file();
		if (path == null || !Files.exists(path)) {
			return;
		}
		Path copy = path.resolveSibling(file.replace(".json", ".before-factions.json"));
		try {
			if (!Files.exists(copy)) {
				Files.copy(path, copy);
			}
		} catch (IOException e) {
			CivilCraft.LOGGER.error("Could not copy {} before the move to factions", path, e);
		}
	}
}
