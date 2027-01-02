
int FUN_0e0bf15e(int param_1)

{
  undefined4 *puVar1;
  int iVar2;
  uint uVar3;
  code *pcVar4;
  
  pcVar4 = *(code **)(*(int *)(param_1 + 8) + 0x30);
  puVar1 = (undefined4 *)0x0;
  if (pcVar4 != (code *)0x0) {
    puVar1 = (undefined4 *)(*pcVar4)();
  }
  iVar2 = 0;
  while( true ) {
    if (puVar1 == (undefined4 *)0x0) {
      return iVar2;
    }
    if ((byte *)*puVar1 == (byte *)0x0) break;
    uVar3 = (uint)*(byte *)*puVar1;
    if (uVar3 == 0) {
      return iVar2;
    }
    iVar2 = iVar2 + uVar3;
    puVar1 = puVar1 + 1;
  }
  return iVar2;
}

