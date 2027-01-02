
undefined4 FUN_0e08b6d8(int param_1,undefined1 *param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  
  iVar1 = DAT_0e08b71c;
  uVar2 = 0;
  if (param_2 != (undefined1 *)0x0) {
    param_1 = param_1 * 0x280;
    iVar3 = DAT_0e08b71c + param_1;
    if (*(char *)(iVar3 + 1) == '\0') {
      *param_2 = *(undefined1 *)((uint)*(byte *)(iVar3 + 3) * 0x19 + param_1 + DAT_0e08b71c + 0xc);
      thunk_FUN_0e0885fc(param_2 + 2,
                         (short)(ushort)*(byte *)(iVar3 + 3) * 0x19 + param_1 + 0xe + iVar1,
                         *(undefined1 *)((uint)*(byte *)(iVar3 + 3) * 0x19 + param_1 + iVar1 + 0xc),
                         param_1 + 0xe,param_4);
      uVar2 = 1;
    }
    else {
      uVar2 = 0;
    }
  }
  return uVar2;
}

