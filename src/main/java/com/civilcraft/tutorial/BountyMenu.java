package com.civilcraft.tutorial;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Menu;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;

/** The bounty altar's menu as the tutorial shows it: one easy bounty and nothing else to choose. */
final class BountyMenu extends Menu {
	BountyMenu(ServerPlayer player) {
		super(player, "&8Bounties", 3);
	}

	@Override
	protected void draw() {
		set(13, Icon.of(Items.PAPER).name("&dThe Overdue Form").lore("&7Easy. Only you can see it.", "&7Hit it until it stops."), () -> {
			close();
			Tutorial.signal(player, "bounty");
		});
	}
}
