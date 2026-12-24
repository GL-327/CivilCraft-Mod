package com.civilcraft.settlement;

import com.civilcraft.core.Tasks;
import com.civilcraft.faction.Faction;
import com.civilcraft.faction.Factions;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import org.jspecify.annotations.Nullable;

/** What players do to a settlement, shared by the town menu and the {@code /town} command. Each returns what to tell the player when it failed. */
final class TownActions {
	private TownActions() {
	}

	static @Nullable String invite(Settlement settlement, ServerPlayer by, String targetName) {
		Faction faction = Factions.byId(settlement.factionId);
		if (faction == null || !faction.has(by.getUUID())) {
			return "You may not invite people to " + settlement.name + ".";
		}
		ServerPlayer target = Tasks.server().getPlayerList().getPlayerByName(targetName);
		if (target == null) {
			return targetName + " is not online.";
		}
		if (!Factions.invite(by, target)) {
			return "The invitation did not go out.";
		}
		Settlements.invite(settlement, target.getUUID());
		return null;
	}

	static @Nullable String join(Settlement settlement, ServerPlayer player) {
		Faction faction = Factions.byId(settlement.factionId);
		if (faction == null) {
			return settlement.name + " has no faction to join.";
		}
		boolean invited = Factions.invitations(player.getUUID()).contains(faction);
		if (!(invited ? Factions.accept(player, faction) : Factions.request(player, faction))) {
			return "You could not join " + settlement.name + ".";
		}
		Settlements.clearInvites(player.getUUID());
		return null;
	}

	static @Nullable String leave(Settlement settlement, ServerPlayer player) {
		return Factions.leave(player) ? null : "You could not leave " + settlement.name + ".";
	}

	static @Nullable String kick(Settlement settlement, ServerPlayer by, UUID target) {
		String name = Settlements.nameOf(target);
		Faction faction = Factions.byId(settlement.factionId);
		String problem = settlement.kick(by.getUUID(), target);
		if (problem == null) {
			if (faction != null) {
				Factions.removeMember(faction, target, "&cYou were removed from " + settlement.name + ".", "&e" + name + " &7was removed by " + by.getPlainTextName());
			}
			Settlements.changed();
			Tags.refreshAll();
		}
		return problem;
	}

	static @Nullable String setSteward(Settlement settlement, ServerPlayer by, UUID target, boolean steward) {
		String problem = settlement.setSteward(by.getUUID(), target, steward);
		if (problem == null) {
			Settlements.changed();
			Settlements.tell(settlement, "&e" + Settlements.nameOf(target) + " &7is now " + (steward ? "a steward." : "a member."));
		}
		return problem;
	}

	static @Nullable String transfer(Settlement settlement, ServerPlayer by, UUID target) {
		String problem = settlement.transfer(by.getUUID(), target);
		if (problem == null) {
			Faction faction = Factions.byId(settlement.factionId);
			if (faction != null) {
				Factions.setLeader(faction, target);
			}
			Settlements.changed();
			Settlements.tell(settlement, "&e" + Settlements.nameOf(target) + " &7is the new Mayor of " + settlement.name + ".");
		}
		return problem;
	}
}
