package com.civilcraft.items.ability.finds;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Clicks;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** Night Porter's Keys: iron doors and iron trapdoors open by hand, wherever somebody may open a chest as well. */
final class PortersKeys {
	private PortersKeys() {
	}

	static void init() {
		Clicks.over(Finds.KEYS, PortersKeys::fits);
	}

	private static boolean fits(ServerLevel level, BlockPos pos) {
		BlockState state = level.getBlockState(pos);
		return state.is(Blocks.IRON_DOOR) || state.is(Blocks.IRON_TRAPDOOR);
	}

	static boolean use(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		BlockPos pos = use.context().block();
		if (pos == null || !fits(level, pos)) {
			return City.refuse(player, "None of them fits that. They are for iron doors.");
		}
		if (!Protection.allow(player, Action.CONTAINER, pos)) {
			return false;
		}
		BlockState state = level.getBlockState(pos);
		if (state.getBlock() instanceof DoorBlock door) {
			door.setOpen(player, level, state, pos, !door.isOpen(state));
		} else {
			boolean opens = !state.getValue(TrapDoorBlock.OPEN);
			level.setBlock(pos, state.setValue(TrapDoorBlock.OPEN, opens), Block.UPDATE_CLIENTS);
			Sfx.play(level, Vec3.atCenterOf(pos), opens ? SoundEvents.IRON_TRAPDOOR_OPEN : SoundEvents.IRON_TRAPDOOR_CLOSE, 1f, 1f);
		}
		Sfx.play(level, Vec3.atCenterOf(pos), City.sound("block.chain.place"), 0.6f, 1.7f);
		return true;
	}
}
