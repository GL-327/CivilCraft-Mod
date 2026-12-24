package com.civilcraft.items.ability.finds;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import com.civilcraft.world.protect.Protection.Verdict;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Closure Notice: a board that says the place is closed. Hostile creatures read it. None of them comes up within 32 blocks of it for twenty
 * minutes. What is there already stays, and what walks in walks in. One notice for each player, and a stop of the server takes them down.
 */
final class Notices {
	static final int STAYS = 24_000;
	static final int WIDE = 32;
	/** Clicking this near one's own notice takes it down. */
	private static final double OWN = 2.5;
	private static final int YELLOW = 0xF2C230;

	private record Notice(ServerLevel level, BlockPos pos, long until, Scene scene) {
	}

	private static final Map<UUID, Notice> UP = new HashMap<>();

	private Notices() {
	}

	static void init() {
		Protection.addRule(query -> query.action() == Action.SPAWN && covers(query.level(), query.pos()) ? Verdict.DENY : Verdict.PASS);
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(20, Notices::look));
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> UP.clear());
	}

	static boolean covers(ServerLevel level, BlockPos pos) {
		for (Notice notice : UP.values()) {
			if (notice.level == level && notice.pos.closerThan(pos, WIDE)) {
				return true;
			}
		}
		return false;
	}

	static boolean post(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		BlockHitResult hit = Finds.aimed(player);
		if (hit == null) {
			return City.refuse(player, "Point at the ground it should stand on.");
		}
		BlockPos pos = hit.getBlockPos().relative(hit.getDirection() == Direction.DOWN ? Direction.UP : hit.getDirection());
		Notice own = UP.get(player.getUUID());
		if (own != null && own.level == level && own.pos.closerThan(pos, OWN)) {
			takeDown(player.getUUID());
			Sfx.play(level, Vec3.atCenterOf(pos), City.sound("block.wood.break"), 0.9f, 1.1f);
			City.tell(player, "&7The notice is down. The place is open again.");
			return true;
		}
		if (!level.getBlockState(pos).canBeReplaced() || level.getBlockState(pos.below()).getCollisionShape(level, pos.below()).isEmpty()) {
			return City.refuse(player, "It needs firm ground to stand on.");
		}
		if (!Protection.allow(player, Action.PLACE, pos)) {
			return false;
		}
		takeDown(player.getUUID());
		UP.put(player.getUUID(), new Notice(level, pos, Tasks.tick() + STAYS, board(level, pos, player.getYRot())));
		Fx.circle(level, Vec3.atBottomCenterOf(pos).add(0, 0.1, 0), WIDE / 2.0, YELLOW, 40);
		Sfx.play(level, Vec3.atCenterOf(pos), City.sound("block.wood.place"), 1f, 0.8f);
		City.tell(player, "&fClosed. &7Nothing hostile comes up within " + WIDE + " blocks for 20 minutes.");
		return true;
	}

	private static Scene board(ServerLevel level, BlockPos pos, float yaw) {
		Scene scene = Scene.at(level, Vec3.atBottomCenterOf(pos)).budget(SceneVfx.Kind.ESSENTIAL, 2);
		scene.add(Displays.viewRange(Finds.piece("notice", Xf.at(0, 0.5, 0).rotY(180 - yaw)), 0.8f));
		TextDisplayElement words = Displays.text(Txt.of("&0&lCLOSED\n&0until further\n&0notice"), Xf.at(0, 0.8, 0).rotY(180 - yaw).move(0, 0, 0.075).scale(0.52f));
		words.setBackground(0);
		scene.add(Displays.viewRange(words, 0.4f));
		return scene.lifetime(STAYS).start();
	}

	private static void takeDown(UUID owner) {
		Notice notice = UP.remove(owner);
		if (notice != null) {
			notice.scene.stop();
		}
	}

	private static void look() {
		for (Map.Entry<UUID, Notice> each : List.copyOf(UP.entrySet())) {
			if (Tasks.tick() >= each.getValue().until) {
				takeDown(each.getKey());
				ServerPlayer owner = Tasks.server().getPlayerList().getPlayer(each.getKey());
				if (owner != null) {
					City.tell(owner, "&7Your closure notice has run out.");
				}
			}
		}
	}
}
