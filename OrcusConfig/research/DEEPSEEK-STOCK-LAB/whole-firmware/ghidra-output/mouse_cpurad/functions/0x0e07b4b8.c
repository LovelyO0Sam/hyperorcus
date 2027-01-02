
void FUN_0e07b4b8(int *param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  byte bVar1;
  undefined4 uVar2;
  undefined8 uVar3;
  
  bVar1 = *(byte *)(param_1 + 1);
  *(undefined4 *)(*param_1 + 0x200) = 0;
  *(undefined4 *)(*param_1 + 4) = 1;
  uVar2 = 0;
  if (param_2 != 0) {
    do {
      uVar3 = FUN_0e07b2a4(param_1);
      uVar2 = (undefined4)((ulonglong)uVar3 >> 0x20);
    } while ((int)uVar3 == 0);
    *(undefined4 *)(*param_1 + 0x500) = 0;
    *(undefined1 *)((uint)bVar1 * 0x14 + DAT_0e07b4f8 + 8) = 1;
  }
  FUN_0e07b2a4(param_1,uVar2,1,param_4);
  return;
}

