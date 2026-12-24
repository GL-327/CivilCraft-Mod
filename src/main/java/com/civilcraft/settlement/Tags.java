package com.civilcraft.settlement;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.faction.Faction;
import com.civilcraft.faction.Factions;
import com.civilcraft.mobs.PlayerPlates;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.scores.PlayerTeam;
import net.minecraft.world.scores.Scoreboard;
import net.minecraft.world.scores.TeamColor;

/**
 * The faction tag in front of members' names, and the faction's colour on the names, in chat, over their heads and in the
 * player list. It is a scoreboard team, which is how vanilla shows such things without any client help. A player already in
 * another team is left alone.
 */
public final class Tags {
	private static final String TEAM_PREFIX = "cc_f_";
	/** Teams made for settlements before factions. They are taken away. */
	private static final String OLD_PREFIX = "cc_s_";

	private Tags() {
	}

	static void init() {
		ServerPlayConnectionEvents.JOIN.register((handler, sender, server) -> Tasks.later(1, () -> refresh(handler.getPlayer())));
	}

	public static void refreshAll() {
		Scoreboard board = Tasks.server().getScoreboard();
		for (PlayerTeam team : board.getPlayerTeams().stream().filter(t -> t.getName().startsWith(TEAM_PREFIX) || t.getName().startsWith(OLD_PREFIX)).toList()) {
			if (team.getName().startsWith(OLD_PREFIX) || Factions.byId(team.getName().substring(TEAM_PREFIX.length())) == null) {
				board.removePlayerTeam(team);
			}
		}
		Tasks.server().getPlayerList().getPlayers().forEach(Tags::refresh);
	}

	static void refresh(ServerPlayer player) {
		Scoreboard board = Tasks.server().getScoreboard();
		PlayerTeam current = board.getPlayersTeam(player.getScoreboardName());
		if (current != null && !current.getName().startsWith(TEAM_PREFIX) && !current.getName().startsWith(OLD_PREFIX) && !current.getName().equals(PlayerPlates.TEAM)) {
			return;
		}
		Faction faction = Factions.of(player.getUUID());
		String wanted = faction == null ? null : TEAM_PREFIX + faction.id;
		if (current != null && !current.getName().equals(wanted)) {
			board.removePlayerFromTeam(player.getScoreboardName(), current);
		}
		if (faction == null) {
			return;
		}
		PlayerTeam team = board.getPlayerTeam(wanted);
		if (team == null) {
			team = board.addPlayerTeam(wanted);
		}
		int rgb = Factions.rgb(faction.color);
		team.setPlayerPrefix(Txt.of(String.format("&#%06x[%s] &r", rgb, Factions.tag(faction))));
		team.setColor(java.util.Optional.of(nearest(rgb)));
		if (current == null || !current.getName().equals(wanted)) {
			board.addPlayerToTeam(player.getScoreboardName(), team);
		}
	}

	/** The one of the sixteen chat colours closest to this colour, for the name in chat. */
	static TeamColor nearest(int rgb) {
		TeamColor best = TeamColor.WHITE;
		long bestDistance = Long.MAX_VALUE;
		for (TeamColor each : TeamColor.values()) {
			if (each.textColor() == null) {
				continue;
			}
			int colour = each.textColor().getValue();
			long dr = ((rgb >> 16) & 255) - ((colour >> 16) & 255);
			long dg = ((rgb >> 8) & 255) - ((colour >> 8) & 255);
			long db = (rgb & 255) - (colour & 255);
			long distance = dr * dr + dg * dg + db * db;
			if (distance < bestDistance) {
				bestDistance = distance;
				best = each;
			}
		}
		return best;
	}
}
