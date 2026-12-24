package com.civilcraft.items.ability.songbird;

import com.civilcraft.items.ability.songbird.NoteFlock.Note;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.concurrent.ThreadLocalRandom;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Display;
import net.minecraft.world.phys.Vec3;

/**
 * The musical notes of The Songbird's Requiem. Java players get hand drawn sprites that burst out, drift unevenly and shrink away,
 * some of them in the wrong colour. Bedrock players get the game's own note particle. How many are alive at once is held down
 * by the cosmetic budget of {@link Scene}.
 */
final class Notes {
	private Notes() {
	}

	private static Random random() {
		return new Random(ThreadLocalRandom.current().nextLong());
	}

	/** A ring of notes thrown out round a point: the start of a launch and the landing of a slam. */
	static void ring(ServerLevel level, Vec3 at, double radius, int count, double rise) {
		play(level, at, NoteFlock.ring(random(), count, radius, rise));
		Viewers.particle(level, at.add(0, 0.4, 0), ParticleTypes.NOTE, Math.min(24, count * 2), radius * 0.4, 0.3, radius * 0.4, 1);
	}

	/** One note that comes off a body in motion and is left behind. */
	static void stream(ServerLevel level, Vec3 at, double rise) {
		Random random = random();
		play(level, at, List.of(NoteFlock.one(random, rise, random.nextInt(7) == 0)));
		Viewers.particle(level, at, ParticleTypes.NOTE, 1, 0.2, 0.2, 0.2, 1);
	}

	/** The notes of a miss: a few of them fall, all of them in the wrong colour. */
	static void missed(ServerLevel level, Vec3 at) {
		Random random = random();
		List<Note> notes = new ArrayList<>();
		for (int i = 0; i < 7; i++) {
			notes.add(NoteFlock.one(random, -0.9, true));
		}
		play(level, at.add(0, 1.2, 0), notes);
		Viewers.particle(level, at.add(0, 0.5, 0), ParticleTypes.NOTE, 10, 0.8, 0.2, 0.8, 0);
	}

	private static void play(ServerLevel level, Vec3 at, List<Note> notes) {
		if (notes.isEmpty()) {
			return;
		}
		Scene scene = Scene.at(level, at).budget(SceneVfx.Kind.COSMETIC, notes.size()).javaOnly();
		int end = 0;
		for (Note note : notes) {
			ItemDisplayElement element = scene.add(Displays.billboard(Displays.fullBright(Displays.item(Fx.stack(note.sprite(), note.rgb()), xf(NoteFlock.birth(note)))),
				Display.BillboardConstraints.CENTER));
			int start = 1 + note.delay();
			int out = NoteFlock.ticks(note, 0);
			int drift = NoteFlock.ticks(note, 1);
			int fade = NoteFlock.ticks(note, 2);
			// It jumps out quickly, then wanders, one way and the other, and last of all it goes dim and small.
			scene.at(start, () -> scene.tween(element, xf(NoteFlock.stage(note, 0)), out));
			scene.at(start + out, () -> scene.tween(element, xf(NoteFlock.stage(note, 1)), drift));
			scene.at(start + out + drift, () -> {
				element.setItem(Fx.stack(note.sprite(), dim(note.rgb(), note.wrong() ? 0.5 : 0.6)));
				scene.tween(element, xf(NoteFlock.stage(note, 2)), fade);
			});
			end = Math.max(end, start + out + drift + fade);
		}
		scene.lifetime(end + 3).start();
	}

	private static Xf xf(NoteFlock.Pose pose) {
		return Xf.at(pose.x(), pose.y(), pose.z()).rotZ(pose.roll()).scale(pose.size());
	}

	private static int dim(int rgb, double k) {
		int r = (int) (((rgb >> 16) & 0xFF) * k);
		int g = (int) (((rgb >> 8) & 0xFF) * k);
		int b = (int) ((rgb & 0xFF) * k);
		return r << 16 | g << 8 | b;
	}
}
