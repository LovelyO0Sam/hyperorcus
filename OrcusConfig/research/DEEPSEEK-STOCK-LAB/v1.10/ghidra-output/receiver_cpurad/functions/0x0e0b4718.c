
undefined4 FUN_0e0b4718(uint3 param_1,undefined4 param_2,undefined4 param_3,uint param_4)

{
  uint uVar1;
  undefined2 local_14;
  undefined2 local_12;
  undefined1 uStack_10;
  undefined1 uStack_f;
  undefined2 uStack_e;
  uint uStack_c;
  
  uStack_10 = (undefined1)param_3;
  uStack_f = (undefined1)((uint)param_3 >> 8);
  uStack_e = (undefined2)((uint)param_3 >> 0x10);
  local_14 = (undefined2)param_2;
  local_12 = (undefined2)((uint)param_2 >> 0x10);
  uVar1 = (uint)param_1;
  if (*DAT_0e0b4750 == 0) {
    uStack_c = param_4;
    thunk_EXT_FUN_230007f8((int)register0x00000054 + -0x15);
    local_12 = 0;
    uStack_10 = 0;
    local_14 = 0x106;
    uStack_f = 0;
    uStack_e = 0;
    uStack_c = uStack_c & 0xffffff00;
    thunk_FUN_230017ec(4,&local_14,8,0x106,uVar1);
  }
  return 1;
}

