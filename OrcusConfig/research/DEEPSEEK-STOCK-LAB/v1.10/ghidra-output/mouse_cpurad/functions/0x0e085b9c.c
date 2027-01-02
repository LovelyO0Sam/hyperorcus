
undefined4 FUN_0e085b9c(undefined4 *param_1)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  
  uVar1 = 0;
  puVar2 = (undefined4 *)*param_1;
  while ((puVar2 != param_1 && (puVar2 != (undefined4 *)0x0))) {
    FUN_0e085b8c(puVar2);
    FUN_0e085ad2(puVar2);
    uVar1 = 1;
    puVar2 = (undefined4 *)*param_1;
  }
  return uVar1;
}

