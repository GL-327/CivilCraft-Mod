package com.civilcraft.items.ability.finds;

import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.shop.Selling;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Clicks;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.RandomizableContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Honest Scales: what the stores would give right now for everything in a chest or in the bag, without going there. */
final class Scales {
	private static final int NAMED = 3;

	private Scales() {
	}

	static void init() {
		Clicks.over(Finds.SCALES, (level, pos) -> level.getBlockEntity(pos) instanceof Container);
	}

	static boolean weigh(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		BlockPos pos = use.context().block();
		boolean chest = pos != null && level.getBlockEntity(pos) instanceof Container;
		if (chest && !Protection.allow(player, Action.CONTAINER, pos)) {
			return false;
		}
		Container load = chest ? open(level, pos) : player.getInventory();
		if (load == null) {
			return City.refuse(player, "Nobody has opened that yet.");
		}
		Selling.Worth worth = Selling.worth(player, load, chest ? load.getContainerSize() : Inventory.INVENTORY_SIZE);
		if (worth.items() == 0) {
			Txt.send(player, "&7The scales stay level. The stores would buy nothing " + (chest ? "in there." : "you carry."));
		} else {
			Txt.send(player, (chest ? "&fIn there: " : "&fIn your bag: ") + "&6" + Txt.num(worth.coins()) + " coins &7for " + Txt.num(worth.items()) + (worth.items() == 1 ? " thing" : " things")
				+ " the stores buy.");
			List<String> parts = new ArrayList<>();
			for (Selling.Part part : worth.parts().subList(0, Math.min(NAMED, worth.parts().size()))) {
				parts.add("&f" + Txt.num(part.count()) + " " + part.name() + " &6" + Txt.num(part.coins()));
			}
			Txt.send(player, "&7Most of it: " + String.join("&7, ", parts));
		}
		Vec3 at = chest ? Vec3.atCenterOf(pos).add(0, 1.1, 0) : player.getEyePosition().add(player.getLookAngle().scale(1.5));
		if (worth.items() > 0) {
			City.shout(level, at, "&6" + Txt.num(worth.coins()), 1.1f, 40);
		}
		Sfx.play(level, at, City.sound("block.chain.place"), 0.8f, 1.5f);
		return true;
	}

	/** Both halves of a double chest. Null while its loot has not been drawn yet, because looking would draw it. */
	private static @Nullable Container open(ServerLevel level, BlockPos pos) {
		Container container = (Container) level.getBlockEntity(pos);
		BlockState state = level.getBlockState(pos);
		if (container instanceof RandomizableContainer random && random.getLootTable() != null) {
			return null;
		}
		if (state.getBlock() instanceof ChestBlock block) {
			Container both = ChestBlock.getContainer(block, state, level, pos, true);
			return both == null ? container : both;
		}
		return container;
	}
}
