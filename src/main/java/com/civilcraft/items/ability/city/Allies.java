package com.civilcraft.items.ability.city;

import com.civilcraft.faction.Factions;
import com.civilcraft.politics.Parties;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;

/** Who counts as somebody's own people: their party and their faction. */
final class Allies {
	private Allies() {
	}

	static boolean of(ServerPlayer player, ServerPlayer other) {
		return player == other || sameParty(player.getUUID(), other.getUUID()) || Factions.together(player.getUUID(), other.getUUID());
	}

	private static boolean sameParty(UUID a, UUID b) {
		var party = Parties.of(a);
		return party != null && party == Parties.of(b);
	}
}
