package com.civilcraft.faction;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.text.Txt;
import eu.pb4.sgui.api.ClickType;
import java.util.List;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ResolvableProfile;

/** Who has asked to join and what the members have said. Left click is yes, right click is no. */
final class RequestsMenu extends PagedMenu<Ballot> {
	private RequestsMenu(ServerPlayer player) {
		super(player, "&8Who wants in");
	}

	static void open(ServerPlayer player) {
		if (Factions.shut(player)) {
			return;
		}
		if (Factions.of(player.getUUID()) == null) {
			Txt.send(player, "&cYou are not in a faction.");
			return;
		}
		new RequestsMenu(player).open();
	}

	@Override
	protected List<Ballot> entries() {
		Faction faction = Factions.of(player.getUUID());
		return faction == null ? List.of() : Factions.ballots(faction);
	}

	@Override
	protected Icon icon(Ballot ballot) {
		Faction faction = Factions.of(player.getUUID());
		int size = faction == null ? 0 : faction.members.size();
		long said = faction == null ? 0 : ballot.yes.stream().filter(faction.members::contains).count();
		ServerPlayer online = Tasks.server().getPlayerList().getPlayer(ballot.applicant);
		ItemStack head = new ItemStack(Items.PLAYER_HEAD);
		if (online != null) {
			head.set(DataComponents.PROFILE, ResolvableProfile.createResolved(online.getGameProfile()));
		}
		boolean mine = ballot.yes.contains(player.getUUID());
		boolean against = ballot.no.contains(player.getUUID());
		return Icon.of(head).name("&f" + Factions.nameOf(ballot.applicant)).lore(
			ballot.agreed ? "&7Asks to join." : "&7Invited. Has not said yes yet.",
			"&7Yes &f" + said + "&7 of &f" + FactionRules.needed(size) + " &7needed, &f" + size + " &7vote",
			mine ? "&aYou said yes." : against ? "&cYou said no." : "&8You have not voted.",
			"", "&aLeft click: yes", "&cRight click: no");
	}

	@Override
	protected void clicked(Ballot ballot, ClickType click) {
		Factions.vote(player, ballot.applicant, !click.isRight);
		refresh();
	}
}
