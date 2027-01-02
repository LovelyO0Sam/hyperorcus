
/* WARNING: Removing unreachable block (ram,0x0e074fe2) */

int FUN_0e074f74(int param_1,int param_2)

{
  char cVar1;
  int iVar2;
  uint *puVar3;
  bool bVar4;
  
  puVar3 = *(uint **)(param_1 + 0x24);
  if (puVar3 == (uint *)0x0) {
    iVar2 = -0x58;
  }
  else {
    cVar1 = *(char *)(DAT_0e074ff8 + param_2);
    if ((char)puVar3[1] == cVar1) {
      iVar2 = -0x78;
    }
    else if (*(char *)(DAT_0e074ffc + param_2) == (char)puVar3[1]) {
      iVar2 = (*(code *)puVar3[2])();
      if (iVar2 < 0) {
        if (param_2 != 2) {
          if (param_2 != 3) {
            return iVar2;
          }
          bVar4 = iVar2 == -0x86;
          while (!bVar4) {
            *puVar3 = *puVar3 | 2;
            bVar4 = true;
          }
        }
        *(char *)(puVar3 + 1) = cVar1;
      }
      else {
        *(char *)(puVar3 + 1) = cVar1;
        if (param_2 == 2) {
          *puVar3 = *puVar3 & 0xfffffffb;
          *puVar3 = *puVar3 & 0xfffffffd;
        }
        iVar2 = 0;
      }
    }
    else {
      iVar2 = -0x86;
    }
  }
  return iVar2;
}

