package com.civilcraft.faction;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Layout;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.gui.Confirm;
import com.civilcraft.core.text.Txt;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/** What a faction can pick when its average file level passes a mark. */
final class PerkMenu extends Menu {
	private PerkMenu(ServerPlayer player) {
		super(player, "&8Faction perks", 5);
	}

	static void open(ServerPlayer player) {
		if (Factions.shut(player)) {
			return;
		}
		if (Factions.of(player.getUUID()) == null) {
			Txt.send(player, "&cYou are not in a faction.");
			return;
		}
		new PerkMenu(player).open();
	}

	@Override
	protected void draw() {
		Faction faction = Factions.of(player.getUUID());
		if (faction == null) {
			close();
			return;
		}
		Factions.refreshMarks(faction);
		int pending = Factions.pending(faction);
		boolean leads = faction.leader.equals(player.getUUID());
		set(4, Icon.of(Items.NETHER_STAR).name("&dPerks").lore(
			"&7Average file level &f" + Math.round(Factions.average(faction)) + " &8| &7marks reached &f" + faction.marks,
			"&7Picks waiting: &f" + pending,
			pending > 0 ? (leads ? "&aPick one below." : "&7The one who leads picks.") : "&7The next pick comes at an average of &f" + (faction.marks + 1) * FactionRules.MARK + "&7.",
			"&8A pick is kept if the average drops. The next waits for its mark."));
		FactionPerk[] perks = FactionPerk.values();
		int[] slots = Layout.grid(1, perks.length);
		for (int i = 0; i < perks.length; i++) {
			FactionPerk perk = perks[i];
			int taken = faction.count(perk);
			Icon icon = Icon.of(item(perk)).name("&f" + perk.label + (taken > 0 ? " &7x" + taken : "")).lore("&7" + perk.text);
			if (leads && pending > 0) {
				set(slots[i], icon.lore("", "&eClick to pick"), () -> Confirm.ask(player, "&8Pick " + perk.label + "?", icon.copy(), () -> {
					Factions.pick(player, perk);
					open(player);
				}));
			} else {
				set(slots[i], icon);
			}
		}
	}

	private static Item item(FactionPerk perk) {
		return switch (perk) {
			case HEALTH -> Items.GOLDEN_APPLE;
			case STAMINA -> Items.SUGAR;
			case SLOT -> Items.PLAYER_HEAD;
			case DEFENSE -> Items.IRON_CHESTPLATE;
			case MINIONS -> Items.CHISELED_STONE_BRICKS;
			case WISDOM -> Items.BOOK;
		};
	}
}
