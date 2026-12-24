package com.civilcraft.politics;

import com.civilcraft.core.config.Config;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.text.Txt;
import com.civilcraft.politics.Election.Contender;
import com.civilcraft.records.Records;
import eu.pb4.sgui.api.ClickType;
import java.util.List;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;

/**
 * The one election screen: who is standing for Chair or Judge, what each would do, and your vote. It also holds your
 * own switch to stand down. Opens from the podium, {@code /vote} and the overview.
 */
final class ElectionMenu extends PagedMenu<Contender> {
	private Office office = Office.CHAIR;

	ElectionMenu(ServerPlayer player) {
		super(player, "&8Election");
		autoRefresh(100);
	}

	/** Opens the screen, or says why it stays shut while elections are switched off. */
	static void show(ServerPlayer player) {
		if (!Config.get().elections) {
			Txt.send(player, "&7" + Election.CLOSED);
			return;
		}
		new ElectionMenu(player).open();
	}

	@Override
	protected List<Contender> entries() {
		return Election.contenders(office, Government.now());
	}

	@Override
	protected void draw() {
		super.draw();
		long now = Government.now();
		UUID me = player.getUUID();
		set(0, tab(Items.GOLDEN_HELMET, Office.CHAIR, "&7Personas and players. The runner-up player", "&7becomes Vice Chair"), () -> switchTo(Office.CHAIR));
		set(2, tab(Items.BOOK, Office.JUDGE, "&7Players only", "&7Whoever wins the Chair is not counted here"), () -> switchTo(Office.JUDGE));
		set(4, Icon.of(Items.CLOCK).name("&6" + Government.phase().label)
			.lore("&7Ends in &f" + Txt.time(Election.timeLeft(now) / 1000),
				"&7Players count as a share of the &f" + Citizens.playerbaseSize(now) + " &7seen in the last " + Config.get().electionPlayerbaseDays + " days.",
				"&7More than half of them for one name wins it outright.",
				"&7Otherwise villagers vote at random and the best combined share wins.",
				Government.state().phase == Phase.VOTING ? "&7Ballots cast so far &f" + Election.turnout() : "&7Voting opens after nominations close"));
		String barred = Election.barred(me, office, now);
		if (barred != null) {
			set(6, Icon.of(Items.BARRIER).name("&cYou are not on this ballot").lore("&7" + barred));
		} else if (Election.withdrawn(me, office)) {
			set(6, Icon.of(Items.EMERALD).name("&aStand for " + office.title).lore("&7You stood down. Click to be on the ballot again."), () -> stand(true));
		} else {
			set(6, Icon.of(Items.REDSTONE).name("&cStand down from " + office.title).lore("&7You are on the ballot. Click to take your name off it."), () -> stand(false));
		}
	}

	private Icon tab(net.minecraft.world.item.Item item, Office which, String... lore) {
		Icon icon = Icon.of(item).name("&6" + which.title).lore(lore);
		return which == office ? icon.glint() : icon;
	}

	private void switchTo(Office which) {
		office = which;
		firstPage();
		refresh();
	}

	private void stand(boolean standing) {
		if (!Config.get().elections) {
			Txt.send(player, "&7" + Election.CLOSED);
			return;
		}
		Election.setStanding(player.getUUID(), office, standing);
		Txt.actionBar(player, standing ? "&aYou are standing for " + office.title : "&7You stood down from " + office.title);
		refresh();
	}

	@Override
	protected Icon icon(Contender contender) {
		UUID id = contender.id();
		Npcs.Persona persona = Npcs.of(id);
		Icon icon;
		if (persona != null) {
			icon = Icon.of(Items.NAME_TAG).name("&f" + persona.name()).lore("&7Site persona", "&o&7" + persona.motto(), "&6Would switch on");
			for (Perk perk : persona.platform()) {
				icon.lore("&f" + perk.label + " &7" + perk.description);
			}
			icon.lore("&6In a crisis &7" + persona.temperament().label + ": " + persona.temperament().about);
		} else {
			icon = Icon.of(Items.PLAYER_HEAD).name("&f" + Citizens.name(id)).lore("&7Player", "&7Playtime &f" + Txt.time(Citizens.playMs(id) / 1000));
			String tag = Parties.tag(id);
			if (!tag.isEmpty()) {
				icon.lore("&7Party " + tag);
			}
			if (id.equals(player.getUUID())) {
				icon.lore("&aThat is you");
			}
		}
		boolean mine = id.equals(Election.ballot(player.getUUID(), office));
		if (Government.phase() != Phase.VOTING) {
			icon.lore("&8Voting opens in " + Txt.time(Election.timeLeft(Government.now()) / 1000));
			return icon;
		}
		icon.lore(mine ? "&aYour vote. Click another to change it." : "&eClick to vote", "&8Ballots are secret. " + Txt.time(Election.timeLeft(Government.now()) / 1000) + " left.");
		return mine ? icon.glint() : icon;
	}

	@Override
	protected void clicked(Contender contender, ClickType click) {
		if (Government.phase() != Phase.VOTING) {
			return;
		}
		String problem = Election.vote(player.getUUID(), office, contender.id(), Government.now());
		if (problem == null) {
			Records.vote(player);
			Txt.actionBar(player, "&aVote cast for " + Citizens.name(contender.id()));
		} else {
			Txt.send(player, "&c" + problem);
		}
		refresh();
	}
}
