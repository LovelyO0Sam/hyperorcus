
void FUN_0e06863c(undefined4 *param_1,undefined4 *param_2)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  undefined4 *puVar4;
  undefined4 *puVar5;
  undefined4 local_2c;
  undefined1 uStack_26;
  undefined2 uStack_22;
  int local_20;
  int local_1c;
  
  if (param_1 == (undefined4 *)0x0) {
    return;
  }
  FUN_0e08864a(param_1,0,0x48);
  iVar1 = FUN_0e07ff9c(param_2);
  if (iVar1 == 0) {
    FUN_0e08864a(&local_2c,0,0x1c);
    uStack_26 = 3;
    uStack_22 = 100;
    param_2 = &local_2c;
    local_20 = DAT_0e0686b4;
    local_1c = DAT_0e0686b4 + 0x14;
  }
  puVar5 = param_2 + 6;
  puVar4 = param_1;
  do {
    uVar2 = *param_2;
    uVar3 = param_2[1];
    param_2 = param_2 + 2;
    *puVar4 = uVar2;
    puVar4[1] = uVar3;
    uVar2 = DAT_0e0686b8;
    puVar4 = puVar4 + 2;
  } while (param_2 != puVar5);
  *puVar4 = *param_2;
  param_1[0xf] = uVar2;
  param_1[0x10] = 0x10001;
  *(undefined2 *)(param_1 + 0x11) = 1;
  FUN_0e07fe3c(param_1);
  return;
}

