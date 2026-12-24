package com.civilcraft.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import net.minecraft.util.thread.BlockableEventLoop;
import net.minecraft.util.thread.ReentrantBlockableEventLoop;
import org.spongepowered.asm.mixin.Mixin;

/**
 * A server that has stopped lets whoever hands it a task run that task on their own thread. Its count of the tasks it is in is a
 * plain number, so two threads counting at once can leave it wrong for good. The server then waits for ever for a task that
 * nobody is running and never gets past "Saving worlds". Here only the server's own thread counts.
 */
@Mixin(ReentrantBlockableEventLoop.class)
abstract class TaskCountMixin<R extends Runnable> extends BlockableEventLoop<R> {
	private TaskCountMixin(String name, boolean flag) {
		super(name, flag);
	}

	@WrapMethod(method = "doRunTask")
	private void civilcraft$countOnlyItsOwn(R task, Operation<Void> counted) {
		if (isSameThread()) {
			counted.call(task);
		} else {
			super.doRunTask(task);
		}
	}
}
