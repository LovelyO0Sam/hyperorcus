
int FUN_0e080060(undefined4 *param_1,undefined4 *param_2)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  undefined4 *puVar4;
  undefined4 *puVar5;
  
  if (param_1 == (undefined4 *)0x0) {
    iVar1 = 0;
  }
  else {
    iVar1 = FUN_0e07ffd4(param_2);
    if (iVar1 != 0) {
      puVar5 = param_2 + 6;
      puVar4 = param_1;
      do {
        uVar2 = *param_2;
        uVar3 = param_2[1];
        param_2 = param_2 + 2;
        *puVar4 = uVar2;
        puVar4[1] = uVar3;
        puVar4 = puVar4 + 2;
      } while (param_2 != puVar5);
      *puVar4 = *param_2;
      FUN_0e07fe74(param_1);
      FUN_0e08004c(param_1);
    }
  }
  return iVar1;
}

