package com.civilcraft.items.ability.campus;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.CustomItems;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LightBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;

/**
 * Wind Up Torch: whoever holds it carries the light along and throws a beam where they look. The light is only told to the players near by and is never in the world, so it
 * leaves nothing behind and keeps no creature away.
 */
final class WindUpTorch {
	private static final int PERIOD = 2;
	/** The light is told again this often, for those who have only just come near. */
	private static final int AGAIN = 20;
	private static final double SEEN = 72;
	private static final int BRIGHT = 15;

	/** How far ahead the beam reaches. Where it meets something there is a second light. */
	private static final double BEAM = 14;
	private static final double NEAR = 3;

	private static final class Lit {
		private final ServerLevel level;
		private Set<BlockPos> cells = Set.of();
		private int since;

		private Lit(ServerLevel level) {
			this.level = level;
		}
	}

	private static final Map<UUID, Lit> LIT = new HashMap<>();

	private WindUpTorch() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			LIT.clear();
			Tasks.every(PERIOD, () -> tick(server));
		});
	}

	private static void tick(MinecraftServer server) {
		for (ServerPlayer player : server.getPlayerList().getPlayers()) {
			follow(player);
		}
		LIT.entrySet().removeIf(entry -> {
			if (server.getPlayerList().getPlayer(entry.getKey()) != null) {
				return false;
			}
			dark(entry.getValue());
			return true;
		});
	}

	static void follow(ServerPlayer player) {
		Lit lit = LIT.get(player.getUUID());
		boolean held = holds(player);
		if (lit != null && (!held || lit.level != player.level())) {
			dark(lit);
			LIT.remove(player.getUUID());
			lit = null;
		}
		if (!held) {
			return;
		}
		if (lit == null) {
			lit = new Lit(player.level());
			LIT.put(player.getUUID(), lit);
		}
		Set<BlockPos> cells = cells(player), before = lit.cells;
		boolean again = ++lit.since >= AGAIN / PERIOD;
		if (again) {
			lit.since = 0;
		}
		lit.cells = cells;
		// The new light first, so that it is never dark in between.
		for (BlockPos cell : cells) {
			if (again || !before.contains(cell)) {
				shine(lit.level, cell);
			}
		}
		for (BlockPos cell : before) {
			if (!cells.contains(cell)) {
				tell(lit.level, cell, lit.level.getBlockState(cell));
			}
		}
	}

	private static boolean holds(ServerPlayer player) {
		return player.isAlive() && !player.isSpectator()
			&& (Campus.TORCH.equals(CustomItems.idOf(player.getMainHandItem())) || Campus.TORCH.equals(CustomItems.idOf(player.getOffhandItem())));
	}

	/** Where it is light: at their head, or beside it when something is in the way there, and where the beam ends. */
	private static Set<BlockPos> cells(ServerPlayer player) {
		Set<BlockPos> cells = new HashSet<>();
		BlockPos head = BlockPos.containing(player.getEyePosition());
		for (BlockPos pos : List.of(head, head.below(), head.above())) {
			if (takes(player.level().getBlockState(pos))) {
				cells.add(pos);
				break;
			}
		}
		HitResult hit = player.pick(BEAM, 1, false);
		if (hit.getType() == HitResult.Type.BLOCK && hit.getLocation().distanceTo(player.getEyePosition()) > NEAR) {
			BlockPos end = ((BlockHitResult) hit).getBlockPos().relative(((BlockHitResult) hit).getDirection());
			if (takes(player.level().getBlockState(end))) {
				cells.add(end);
			}
		}
		return cells;
	}

	private static boolean takes(BlockState state) {
		return state.isAir() || state.is(Blocks.WATER) && state.getFluidState().isSource();
	}

	private static void shine(ServerLevel level, BlockPos cell) {
		boolean water = level.getFluidState(cell).is(Fluids.WATER);
		tell(level, cell, Blocks.LIGHT.defaultBlockState().setValue(LightBlock.LEVEL, BRIGHT).setValue(LightBlock.WATERLOGGED, water));
	}

	private static void dark(Lit lit) {
		lit.cells.forEach(cell -> tell(lit.level, cell, lit.level.getBlockState(cell)));
	}

	private static void tell(ServerLevel level, BlockPos pos, BlockState state) {
		ClientboundBlockUpdatePacket packet = new ClientboundBlockUpdatePacket(pos, state);
		for (ServerPlayer viewer : level.players()) {
			if (viewer.connection != null && viewer.blockPosition().closerThan(pos, SEEN)) {
				viewer.connection.send(packet);
			}
		}
	}
}
