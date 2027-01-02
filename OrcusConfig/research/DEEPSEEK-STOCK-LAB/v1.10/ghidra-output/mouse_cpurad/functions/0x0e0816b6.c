
undefined4
FUN_0e0816b6(int param_1,int param_2,undefined1 param_3,undefined1 param_4,undefined1 param_5)

{
  int iVar1;
  undefined4 uVar2;
  
  FUN_0e08168c();
  if ((int)((uint)*(byte *)(param_1 + 0x70) << 0x1e) < 0) {
    uVar2 = 0xffffff88;
    goto LAB_0e0816ea;
  }
  if (param_2 == 0) {
    iVar1 = *(int *)(param_1 + 0x74);
LAB_0e0816da:
    if (iVar1 != 0) {
      uVar2 = 0;
      *(undefined1 *)(iVar1 + 4) = param_3;
      *(undefined1 *)(iVar1 + 5) = param_4;
      *(undefined1 *)(iVar1 + 6) = param_5;
      goto LAB_0e0816ea;
    }
  }
  else if (param_2 == 1) {
    iVar1 = *(int *)(param_1 + 0x78);
    goto LAB_0e0816da;
  }
  uVar2 = 0xffffffea;
LAB_0e0816ea:
  thunk_FUN_0e07d684(param_1 + 4);
  return uVar2;
}

