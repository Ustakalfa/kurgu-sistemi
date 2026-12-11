#!/bin/sh
photocraft-cli run --new '{"width":3840,"height":2160,"mode":"RGB","depth":8}' \
  --params '{"from":"#101629","to":"#1e7e86","angle":25}' --cmd layer.newFillLayer.gradient \
  --out ornek.pcraft
