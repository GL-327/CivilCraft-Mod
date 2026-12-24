package com.civilcraft.faction;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.gui.Confirm;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Layout;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.gui.PlayerPicker;
import com.civilcraft.core.gui.TextInput;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.CustomItems;
import com.civilcraft.settlement.Settlement;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ResolvableProfile;

/** The player's own faction: who is in it, what it has earned and what can be done with it. */
final class FactionMenu extends Menu {
	private static final int SHOWN = 10;

	private FactionMenu(ServerPlayer player) {
		super(player, "&8Faction", 6);
	}

	static void open(ServerPlayer player) {
		if (Factions.shut(player)) {
			return;
		}
		new FactionMenu(player).open();
	}

	@Override
	protected void draw() {
		Faction faction = Factions.of(player.getUUID());
		if (faction == null) {
			drawNone();
			return;
		}
		Factions.refreshMarks(faction);
		boolean leads = faction.leader.equals(player.getUUID());
		int size = faction.members.size();
		Settlement settlement = Factions.settlement(faction);
		Icon about = Icon.of(Items.SHIELD).name(Factions.code(faction) + Factions.label(faction)).lore(
			"&7A few files the chip keeps together.",
			"&7Members cannot hurt one another.",
			"&7Skills, bestiary, collections, chips and Store",
			"&7finds are added up. Research is one tree.",
			"",
			"&7Members &f" + size + "&7/&f" + Factions.capacity(faction) + " &8| &7Average file level &f" + Math.round(Factions.average(faction)),
			"&7Research costs &f+" + Math.round((FactionRules.costFactor(size) - 1) * 100) + "% &7with " + size + " of you.",
			"&7New members need &f" + FactionRules.needed(size) + " &7of " + size + " to say yes.");
		if (leads) {
			set(4, about.lore("", "&eClick to rename the faction"), () -> TextInput.ask(player, "&8Faction name", Factions.label(faction), text -> {
				Factions.rename(player, text);
				open(player);
			}));
		} else {
			set(4, about);
		}
		List<ServerPlayer> located = Factions.located(player);
		for (int i = 0; i < Math.min(size, SHOWN); i++) {
			UUID id = faction.members.get(i);
			ServerPlayer online = Tasks.server().getPlayerList().getPlayer(id);
			ItemStack head = new ItemStack(Items.PLAYER_HEAD);
			if (online != null) {
				head.set(DataComponents.PROFILE, ResolvableProfile.createResolved(online.getGameProfile()));
			}
			boolean mayKick = leads && !id.equals(player.getUUID());
			Icon icon = Icon.of(head).name("&f" + Factions.nameOf(id) + (id.equals(faction.leader) ? " &e(leader)" : ""))
				.lore(online != null ? "&aOnline" : "&7Offline");
			if (online != null && located.contains(online)) {
				icon.lore("&7At &f" + Factions.where(player, online));
			}
			if (mayKick) {
				icon.lore("&cClick to remove from the faction");
				set(Layout.list(1, i), icon, () -> Confirm.ask(player, "&4Remove " + Factions.nameOf(id) + "?", Icon.of(Items.BARRIER).name("&cRemove"), () -> {
					Factions.kick(player, id);
					open(player);
				}));
			} else {
				set(Layout.list(1, i), icon);
			}
		}
		int[] top = Layout.row(3, 5);
		int pending = Factions.pending(faction);
		Icon perks = Icon.of(Items.NETHER_STAR).name("&dPerks" + (pending > 0 ? " &e(" + pending + " to pick)" : ""))
			.lore("&7One pick each time the average file level", "&7passes a multiple of " + FactionRules.MARK + ".", "&7Picks taken: &f" + faction.picks.size(), "", "&eClick to open");
		set(top[0], pending > 0 ? perks.glint() : perks, () -> PerkMenu.open(player));
		set(top[1], Icon.of(Items.CHISELED_STONE_BRICKS).name("&aMinions").lore("&7Every member's minions, and a way", "&7to collect from all of them."), () -> MinionsMenu.open(player));
		int asks = Factions.ballots(faction).size();
		Icon requests = Icon.of(Items.WRITABLE_BOOK).name("&eWho wants in" + (asks > 0 ? " &f(" + asks + ")" : "")).lore("&7Vote yes or no on those who asked.");
		set(top[2], asks > 0 ? requests.glint() : requests, () -> RequestsMenu.open(player));
		if (leads && size < Factions.capacity(faction)) {
			set(top[3], Icon.of(Items.PAPER).name("&aInvite someone").lore("&7Your invitation is your yes.", "&8Also /f invite <player>"), () -> {
				List<ServerPlayer> others = new ArrayList<>(Tasks.server().getPlayerList().getPlayers());
				others.removeIf(other -> other == player || Factions.of(other.getUUID()) != null);
				PlayerPicker.choose(player, "&8Invite to your faction", others, other -> List.of("&eClick to invite"), other -> {
					Factions.invite(player, other);
					open(player);
				}, () -> open(player));
			});
		}
		if (settlement != null) {
			set(top[4], Icon.of(Items.BELL).name("&6" + settlement.name).lore("&7" + settlement.tierInfo().name() + " &8| &7citizens &f" + settlement.citizens.size(),
				"&7The settlers buy and sell at better rates", "&7the higher the tier. Find them in town.", "", "&eClick to open the town menu"),
				() -> com.civilcraft.settlement.TownMenu.openOwn(player));
		} else if (leads && !faction.stoneGiven) {
			set(top[4], Icon.of(Items.LODESTONE).name("&6Take a Cornerstone").lore("&7Free. Place it at least 400 blocks from the Capitol", "&7to found the faction's settlement."), () -> {
				faction.stoneGiven = true;
				Factions.save();
				ItemStack stone = CustomItems.stack("settlement_cornerstone", 1);
				if (!player.getInventory().add(stone)) {
					player.drop(stone, false, net.minecraft.util.Prediction.PREDICTED);
				}
				refresh();
			});
		}
		int[] bottom = Layout.row(4, 5);
		if (leads) {
			DyeColor dye = DyeColor.byName(faction.color, DyeColor.WHITE);
			set(bottom[0], Icon.of(Items.BANNER.pick(dye)).name("&eColour").lore("&7Now: " + Factions.code(faction) + Factions.label(faction), "&7Names, tag and banner take it.", "", "&aClick for the next colour"), () -> {
				Factions.recolour(faction, DyeColor.byId((dye.getId() + 1) % DyeColor.values().length).getName());
				refresh();
			});
		}
		boolean coords = Factions.sharesCoords(player);
		set(bottom[1], Icon.of(Items.COMPASS).name("&eCoordinates: " + (coords ? "&aOn" : "&cOff"))
			.lore("&7Your faction sees where you are and you", "&7see where they are, on the sidebar,", "&7the minimap and here. Off hides both.", "&8Also /f coords", "", "&eClick to toggle"), () -> {
			Factions.toggleCoords(player);
			refresh();
		});
		set(bottom[2], Icon.of(Items.FILLED_MAP).name("&bEvery faction").lore("&7Who is in each and which have room."), () -> FactionList.open(player));
		set(bottom[3], Icon.of(Items.OAK_DOOR).name("&cLeave the faction").lore("&7You keep what was researched.", "&7You cannot join another for " + FactionRules.REJOIN_DAYS + " days."), () ->
			Confirm.ask(player, "&4Leave " + Factions.label(faction) + "?", Icon.of(Items.OAK_DOOR).name("&cLeave"), () -> {
				Factions.leave(player);
				open(player);
			}));
	}

	private void drawNone() {
		set(4, Icon.of(Items.SHIELD).name("&bFaction").lore("&7You are in none.", "&7A faction is free to start and holds " + FactionRules.BASE_MEMBERS + " to begin with."));
		List<Faction> invitations = Factions.invitations(player.getUUID());
		int[] row = Layout.row(2, 3);
		set(row[0], Icon.of(Items.NAME_TAG).name("&aStart a faction").lore("&7Type a name, " + FactionNames.MIN + " to " + FactionNames.MAX + " characters.", "&8Also /f create <name>"), () ->
			TextInput.ask(player, "&8Name your faction", player.getPlainTextName(), text -> {
				Factions.create(player, text);
				open(player);
			}));
		set(row[1], Icon.of(Items.FILLED_MAP).name("&bEvery faction").lore("&7Who is in each. Ask to join one."), () -> FactionList.open(player));
		Icon invited = Icon.of(Items.WRITABLE_BOOK).name("&eInvitations &f(" + invitations.size() + ")")
			.lore(invitations.isEmpty() ? List.of("&7Nobody has asked you.") : invitations.stream().map(faction -> "&7" + Factions.label(faction)).toList());
		set(row[2], invitations.isEmpty() ? invited : invited.glint(), () -> {
			if (invitations.size() == 1) {
				Factions.accept(player, invitations.getFirst());
				open(player);
			} else if (!invitations.isEmpty()) {
				Txt.send(player, "&7More than one has asked you. &f/f accept <name>");
			}
		});
	}
}
