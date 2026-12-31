package com.elementalblades.client;

import com.elementalblades.ElementalBlades;
import com.elementalblades.entity.CharacterEntity;
import com.elementalblades.entity.Hero;
import net.minecraft.client.renderer.entity.BipedRenderer;
import net.minecraft.client.renderer.entity.EntityRendererManager;
import net.minecraft.client.renderer.entity.layers.BipedArmorLayer;
import net.minecraft.client.renderer.entity.model.BipedModel;
import net.minecraft.client.renderer.entity.model.PlayerModel;
import net.minecraft.util.ResourceLocation;

public class CharacterRenderer extends BipedRenderer<CharacterEntity, PlayerModel<CharacterEntity>> {

    private final ResourceLocation texture;

    public CharacterRenderer(EntityRendererManager manager, Hero hero) {
        super(manager, new PlayerModel<>(0.0F, false), 0.5F);
        this.texture = new ResourceLocation(ElementalBlades.MOD_ID, "textures/entity/" + hero.id() + ".png");
        addLayer(new BipedArmorLayer<>(this,
                new BipedModel<CharacterEntity>(0.5F), new BipedModel<CharacterEntity>(1.0F)));
    }

    @Override
    public ResourceLocation getTextureLocation(CharacterEntity entity) {
        return texture;
    }
}
