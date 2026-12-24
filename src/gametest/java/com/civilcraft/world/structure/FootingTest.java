package com.civilcraft.world.structure;

import com.civilcraft.world.capitol.Capitol;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.List;
import java.util.UUID;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;

/** Whoever stands where a world boss's ground goes up comes out under the open sky, and nothing is dropped when it goes again. */
public class FootingTest {
	private static final int HALF = 40;
	private static final int FLOOR = 60;

	@GameTest(maxTicks = 200)
	public void theBenchmarkClosesNobodyIn(GameTestHelper helper) {
		everySpot(helper, "levelling_ground", 0);
	}

	@GameTest(maxTicks = 200)
	public void highwaterClosesNobodyIn(GameTestHelper helper) {
		everySpot(helper, "dry_harbour", 1);
	}

	@GameTest(maxTicks = 200)
	public void theSecondSunClosesNobodyIn(GameTestHelper helper) {
		everySpot(helper, "sundial_court", 2);
	}

	private static void everySpot(GameTestHelper helper, String spec, int lane) {
		ServerLevel level = helper.getLevel();
		BlockPos capitol = Capitol.center();
		BlockPos at = new BlockPos(capitol.getX() - 9000, FLOOR + 1, capitol.getZ() - 9000 - lane * 400);
		for (int x = at.getX() - HALF >> 4; x <= at.getX() + HALF >> 4; x++) {
			for (int z = at.getZ() - HALF >> 4; z <= at.getZ() + HALF >> 4; z++) {
				level.setChunkForced(x, z, true);
			}
		}
		pad(level, at);
		ServerPlayer player = player(helper);
		for (int turn = 0; turn < 4; turn++) {
			Arenas.Result result = Arenas.place(level, spec, turn, at.getX(), at.getZ());
			helper.assertTrue(result.arena() != null, spec + " did not go up: " + result.refusal());
			Arenas.Arena arena = result.arena();
			AABB box = arena.footprint();
			int moved = 0;
			for (double x = box.minX + 0.5; x < box.maxX; x++) {
				for (double z = box.minZ + 0.5; z < box.maxZ; z++) {
					player.setPos(x, at.getY(), z);
					if (Footing.open(level, player)) {
						continue;
					}
					moved++;
					helper.assertTrue(Footing.free(level, player), spec + " turned " + turn + " has no way out for somebody at " + x + " " + z);
					helper.assertTrue(Footing.open(level, player), spec + " turned " + turn + " leaves somebody from " + x + " " + z + " shut in at " + player.position());
					helper.assertTrue(player.getY() <= at.getY() + 12, spec + " turned " + turn + " sets somebody from " + x + " " + z + " up at " + player.position());
				}
			}
			helper.assertTrue(moved > 0, spec + " covers nobody at all, so nothing was tried");
			Arenas.restore(arena, true);
			List<ItemEntity> litter = level.getEntitiesOfClass(ItemEntity.class, box.inflate(4));
			helper.assertTrue(litter.isEmpty(), spec + " dropped " + litter.size() + " things when it went, " + (litter.isEmpty() ? "" : litter.getFirst().getItem()) + " among them");
		}
		helper.succeed();
	}

	private static void pad(ServerLevel level, BlockPos at) {
		BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
		int flags = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;
		for (int x = at.getX() - HALF; x <= at.getX() + HALF; x++) {
			for (int z = at.getZ() - HALF; z <= at.getZ() + HALF; z++) {
				for (int y = FLOOR - 9; y <= FLOOR + 50; y++) {
					level.setBlock(pos.set(x, y, z), (y <= FLOOR ? Blocks.STONE : Blocks.AIR).defaultBlockState(), flags);
				}
			}
		}
	}

	private static ServerPlayer player(GameTestHelper helper) {
		MinecraftServer server = helper.getLevel().getServer();
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "Bystander"), false);
		ServerPlayer player = new ServerPlayer(server, helper.getLevel(), cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		new EmbeddedChannel(connection);
		new ServerGamePacketListenerImpl(server, connection, player, cookie);
		return player;
	}
}
