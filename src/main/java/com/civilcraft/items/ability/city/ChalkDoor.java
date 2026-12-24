package com.civilcraft.items.ability.city;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Film;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** What there is to see of one chalk door: lines that draw themselves behind a piece of chalk, and the film that opens between them. */
final class ChalkDoor {
	private static final int WHITE = 0xF6F3EA;
	private static final int LIT = 0xB4FFF1;
	private static final int GOLD = 0xFFDF7A;
	private static final Film.View HALL = new Film.View("chalk", 0x9FF2E6);
	private static final SoundEvent SCRATCH = City.sound("block.calcite.hit");
	private static final double OUT = 0.012;
	/** From the middle of the chalk to its tip at the size it is drawn here, and how far it leans out of the wall. */
	private static final float STICK = 0.62f;
	private static final double TIP = 0.69 * STICK;
	private static final float LEAN = 58;
	/** Marks that appear round an open door: across, up, size and which drawing. */
	private static final double[][] MARKS = {{-0.93, 1.78, 0.3, 0}, {0.95, 1.5, 0.26, 1}, {-0.9, 0.95, 0.24, 1}, {0.92, 0.62, 0.3, 0}, {0.02, 2.8, 0.34, 0}};

	private record Line(ItemDisplayElement element, DoorSketch.Stroke stroke, int index) {
	}

	private record Mark(ItemDisplayElement element, double x, double y, float size, float spin) {
	}

	final DoorSpot spot;
	private final List<DoorSketch.Stroke> strokes;
	private final List<Line> lines = new ArrayList<>();
	private final List<Mark> marks = new ArrayList<>();
	private Scene scene;
	private @Nullable Film film;
	private boolean open;

	ChalkDoor(DoorSpot spot) {
		this.spot = spot;
		strokes = DoorSketch.strokes(spot.wall(2));
		scene = scene();
		sketch();
		scene.start();
	}

	/** Ticks from the first line to the last. */
	int drawn() {
		return DoorSketch.ticks(strokes);
	}

	private Scene scene() {
		Scene made = Scene.at(spot.level(), spot.foot()).budget(SceneVfx.Kind.ESSENTIAL, strokes.size() + 9).javaOnly();
		made.every(12, this::forBedrock);
		return made;
	}

	private Xf line(DoorSketch.Stroke stroke, int index, double part, double wide) {
		return spot.on(stroke.x0(), stroke.y0(), OUT + index * 0.0007).rotZ((float) stroke.angle()).scale((float) (stroke.length() * part), (float) wide, 1);
	}

	private ItemDisplayElement mark(String name, int colour, Xf xf) {
		return Displays.viewRange(Parts.lit(name, colour, xf), 0.8f);
	}

	private void sketch() {
		ServerLevel level = spot.level();
		DoorSketch.Stroke first = strokes.getFirst();
		ItemDisplayElement chalk = scene.add(Displays.viewRange(Parts.thing(City.CHALK, stick(first.x0(), first.y0(), 0)), 0.8f));
		for (int i = 0; i < strokes.size(); i++) {
			DoorSketch.Stroke stroke = strokes.get(i);
			int index = i;
			scene.at(stroke.start() + 1, () -> {
				ItemDisplayElement element = scene.add(mark("chalk_line", WHITE, line(stroke, index, 0.02, stroke.wide())));
				lines.add(new Line(element, stroke, index));
				scene.at(scene.age() + 1, () -> scene.tween(element, line(stroke, index, 1, stroke.wide()), stroke.ticks()));
				scene.tween(chalk, Parts.own(stick(stroke.x1(), stroke.y1(), index % 2 == 0 ? 9 : -9)), stroke.ticks());
				Vec3 a = spot.at(stroke.x0(), stroke.y0(), 0.06), b = spot.at(stroke.x1(), stroke.y1(), 0.06);
				Sfx.play(level, a, SCRATCH, 0.7f, 1.5f + level.getRandom().nextFloat() * 0.5f);
				Sfx.play(level, a, SoundEvents.BRUSH_GENERIC, 0.35f, 1.7f);
				Sfx.line(level, a, b, Viewers.dust(WHITE, 0.45f), 0.22);
				Viewers.line(level, a, b, Viewers.dust(WHITE, 0.9f), 0.12);
			});
		}
		scene.at(drawn() + 2, () -> {
			marks.add(knob());
			scene.tween(chalk, Parts.own(stick(0.5, 1.2, 30)).move(0, 0.4, 0).scale(0.01f), 7);
			Sfx.play(level, spot.at(0, 1, 0.2), SCRATCH, 0.8f, 1.7f);
		});
		scene.at(drawn() + 10, () -> scene.remove(chalk));
	}

	private Mark knob() {
		return new Mark(scene.add(mark("chalk_ring", WHITE, spot.on(0.42, 1, OUT + 0.02).scale(0.15f))), 0.42, 1, 0.15f, 0);
	}

	/** The chalk itself with its tip on a point of the wall. */
	private Xf stick(double x, double y, float roll) {
		double a = Math.toRadians(LEAN);
		return spot.on(x, y + TIP * Math.cos(a), OUT + TIP * Math.sin(a)).rotZ(roll).rotX(LEAN).scale(STICK);
	}

	/** The lines light up, the wall between them turns into a way and small drawings appear round it. */
	void open() {
		open = true;
		ServerLevel level = spot.level();
		for (Line line : lines) {
			line.element().setItem(Parts.stack("chalk_line", LIT));
		}
		scene.touch();
		Vec3 middle = spot.at(0, 1, 0.2);
		Sfx.play(level, middle, SoundEvents.AMETHYST_BLOCK_RESONATE, 1f, 0.8f);
		Sfx.play(level, middle, SoundEvents.WOODEN_DOOR_OPEN, 0.8f, 0.7f);
		Sfx.risingChime(level, middle, 4, 2, 1.1f);
		film(8);
		film.burst();
	}

	private void film(int ticks) {
		film = Film.hang(scene, spot.offset(0, DoorSketch.HEIGHT / 2 + 0.01, 0.05), spot.front(), DoorSketch.WIDTH, DoorSketch.HEIGHT, false, HALL);
		scene.at(scene.age() + 1, () -> film.open(ticks));
		film.live(List.of());
		for (int i = 0; i < MARKS.length; i++) {
			double[] m = MARKS[i];
			if (!wallAt(m[0], m[1])) {
				continue;
			}
			float turn = i % 2 == 0 ? 60 : -90, size = (float) m[2];
			ItemDisplayElement element = scene.add(mark(m[3] == 0 ? "chalk_star" : "chalk_swirl", i % 2 == 0 ? GOLD : LIT, at(m[0], m[1], 0.01f, 0)));
			marks.add(new Mark(element, m[0], m[1], size, turn));
			scene.at(scene.age() + 3 + i * 2, () -> scene.tween(element, at(m[0], m[1], size * 1.35f, turn / 2), 4));
			scene.at(scene.age() + 7 + i * 2, () -> scene.tween(element, at(m[0], m[1], size, turn), 5));
		}
		int[] beat = {0};
		scene.every(16, () -> {
			beat[0]++;
			for (Mark mark : marks) {
				if (mark.spin() != 0) {
					scene.tween(mark.element(), at(mark.x(), mark.y(), mark.size() * (beat[0] % 2 == 0 ? 1 : 0.84f), mark.spin() * (1 + beat[0] * 0.3f)), 16);
				}
			}
		});
	}

	private Xf at(double x, double y, float size, float turn) {
		return spot.on(x, y, OUT + 0.02).rotZ(turn).scale(size);
	}

	/** Whether the wall goes on behind a drawing beside or over the door. */
	private boolean wallAt(double x, double y) {
		BlockPos at = BlockPos.containing(spot.at(x, y, -0.5));
		return spot.level().getBlockState(at).isFaceSturdy(spot.level(), at, spot.front())
			&& spot.level().getBlockState(at.relative(spot.front())).getCollisionShape(spot.level(), at.relative(spot.front())).isEmpty();
	}

	/** Somebody has come out of this door or gone in. */
	void ripple() {
		if (film != null) {
			film.burst();
		}
		Vec3 middle = spot.at(0, 1, 0.3);
		Sfx.play(spot.level(), middle, SoundEvents.AMETHYST_BLOCK_CHIME, 0.9f, 1.2f);
		Sfx.play(spot.level(), middle, SoundEvents.CHORUS_FRUIT_TELEPORT, 0.35f, 1.6f);
	}

	/** Draws it again, finished, when its part of the world was away for a while. */
	void refresh() {
		if (!scene.isEnded() || !spot.isLoaded()) {
			return;
		}
		lines.clear();
		marks.clear();
		scene = scene();
		for (int i = 0; i < strokes.size(); i++) {
			lines.add(new Line(scene.add(mark("chalk_line", open ? LIT : WHITE, line(strokes.get(i), i, 1, strokes.get(i).wide()))), strokes.get(i), i));
		}
		marks.add(knob());
		if (open) {
			film(4);
		}
		scene.start();
	}

	/** The way shuts and the chalk comes off the wall. */
	void wipe() {
		if (scene.isEnded()) {
			return;
		}
		ServerLevel level = spot.level();
		if (film != null) {
			film.shut(6);
			Sfx.play(level, spot.at(0, 1, 0.2), SoundEvents.WOODEN_DOOR_CLOSE, 0.8f, 0.8f);
		}
		for (Line line : lines) {
			scene.tween(line.element(), line(line.stroke(), line.index(), 1, 0.02).move(0, -0.12, 0), 8);
		}
		for (Mark mark : marks) {
			scene.tween(mark.element(), at(mark.x(), mark.y() - 0.15, 0.01f, mark.spin()), 8);
		}
		Sfx.play(level, spot.at(0, 1, 0.2), SoundEvents.BRUSH_SAND, 0.8f, 1.2f);
		Vec3 middle = spot.at(0, 1.1, 0.1);
		level.sendParticles(Viewers.dust(WHITE, 0.8f), middle.x, middle.y, middle.z, 40, 0.3, 0.55, 0.3, 0);
		scene.lifetime(scene.age() + 10);
	}

	/** Bedrock has no displays, so its players see the frame as a line of dust. An open door is drawn by the film. */
	private void forBedrock() {
		if (Viewers.bedrockNear(spot.level(), spot.foot()).isEmpty()) {
			return;
		}
		for (int i = 0; i < Math.min(lines.size(), 4); i++) {
			DoorSketch.Stroke s = strokes.get(i);
			Viewers.line(spot.level(), spot.at(s.x0(), s.y0(), 0.06), spot.at(s.x1(), s.y1(), 0.06), Viewers.dust(open ? LIT : WHITE, 0.8f), 0.16);
		}
	}
}
